<?php

namespace Tests;

use App\Models\Issue;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Foundation\Testing\TestCase;
use Laravel\Sanctum\Sanctum;

class InboxTest extends TestCase
{
    use RefreshDatabase;

    public function test_follow_inbox_visibility_and_read_scope(): void
    {
        $this->seed();
        $item = Issue::where('status', 'in_progress')->firstOrFail();
        $student = $item->reporter;
        $staff = $item->assignee;
        $base = '/api/v1/issues/'.$item->id;
        $inbox = '/api/v1/notifications';
        $this->getJson($inbox)->assertUnauthorized();
        $this->postJson('/api/v1/live-ticket')->assertUnauthorized();
        Sanctum::actingAs($staff);
        $this->postJson($base.'/comments', ['body' => 'Team note', 'is_internal' => true])->assertCreated();
        Sanctum::actingAs($student);
        $this->getJson($inbox)->assertJsonPath('unread', 0);
        $this->getJson($base)->assertJsonPath('data.following', true);
        Sanctum::actingAs($staff);
        $this->postJson($base.'/comments', ['body' => 'On site'])->assertCreated();
        Sanctum::actingAs($student);
        $id = $this->getJson($inbox)->assertOk()->assertJsonPath('unread', 1)
            ->assertJsonPath('items.data.0.event', 'comment')->assertJsonPath('items.data.0.issue_id', $item->id)
            ->assertDontSee('Team note')->json('items.data.0.id');
        Sanctum::actingAs(User::factory()->create()->forceFill(['role' => 'student', 'status' => 'active']));
        $this->patchJson("$inbox/$id")->assertNotFound();
        $this->putJson($base.'/follow', ['following' => true])->assertForbidden();
        Sanctum::actingAs($student);
        $this->patchJson("$inbox/$id")->assertNoContent();
        $this->getJson($inbox)->assertJsonPath('unread', 0);
        $this->putJson($base.'/follow', ['following' => false])->assertOk();
        Sanctum::actingAs($staff);
        $this->postJson($base.'/comments', ['body' => 'New message'])->assertCreated();
        $this->patchJson($base.'/status', ['status' => 'resolved'])->assertOk();
        Sanctum::actingAs($student);
        $this->getJson($inbox)->assertJsonPath('unread', 1)->assertJsonPath('items.total', 2);
        $this->patchJson($inbox.'/all')->assertNoContent();
        $this->getJson($inbox)->assertJsonPath('unread', 0);
    }

    public function test_followed_list_keeps_role_scope_and_combines_filters(): void
    {
        $this->seed();
        $item = Issue::where('status', 'in_progress')->firstOrFail();
        $list = '/api/v1/issues?following=1';
        $this->getJson($list)->assertUnauthorized();

        $admin = User::where('role', 'admin')->firstOrFail();
        Sanctum::actingAs($admin);
        $admin->followedIssues()->detach();
        $this->getJson($list)->assertOk()->assertJsonCount(0, 'data');
        $this->putJson('/api/v1/issues/'.$item->id.'/follow', ['following' => true])->assertOk();
        $this->getJson($list)->assertJsonCount(1, 'data')->assertJsonPath('data.0.id', $item->id);
        $this->getJson($list.'&status=in_progress')->assertJsonCount(1, 'data');
        $this->getJson($list.'&status=closed')->assertJsonCount(0, 'data');
        $this->getJson('/api/v1/issues')->assertJsonPath('meta.total', Issue::count());
        foreach (['0', 'yes', ''] as $value) {
            $this->getJson('/api/v1/issues?following='.$value)->assertUnprocessable();
        }

        // Old bookmarks must not expose reports outside the account's current access.
        foreach (['student', 'staff'] as $role) {
            $other = User::factory()->create()->forceFill(['role' => $role, 'status' => 'active']);
            $other->followedIssues()->attach($item->id);
            Sanctum::actingAs($other);
            $this->getJson($list)->assertOk()->assertJsonCount(0, 'data');
        }

        Sanctum::actingAs($admin);
        $this->putJson('/api/v1/issues/'.$item->id.'/follow', ['following' => false])->assertOk();
        $this->getJson($list)->assertJsonCount(0, 'data');
    }
}
