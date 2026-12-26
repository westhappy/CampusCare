<?php
namespace Tests;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Foundation\Testing\TestCase;
use Laravel\Sanctum\Sanctum;

class ReportTest extends TestCase
{
    use RefreshDatabase;

    private function student(string $name = 'one'): User
    {
        $u = new User(['name'=>$name, 'email'=>$name.'@example.org','password'=>bin2hex(random_bytes(12))]);
        $u->status = 'active';
        $u->save();
        return $u->refresh();
    }

    private function report(): array
    {
        return ['title'=>'No cooling','description'=>'Warm air','category_id'=>2,'priority'=>'medium',
            'location_building'=>'Block A','location_floor'=>'3','location_room'=>'301'];
    }

    public function test_guest_cannot_submit(): void
    {
        $this->postJson('/api/v1/issues',$this->report())->assertUnauthorized();
    }

    public function test_create_read_history_and_deny_unrelated_student(): void
    {
        $owner = $this->student();
        Sanctum::actingAs($owner);
        $id = $this->postJson('/api/v1/issues',$this->report())->assertCreated()
            ->assertJsonPath('data.reporter_id',$owner->id)->assertJsonPath('data.status','submitted')->json('data.id');
        $this->assertDatabaseHas('issue_history',['issue_id'=>$id,'changed_by'=>$owner->id,'new_status'=>'submitted']);
        $this->getJson('/api/v1/issues/'.$id)->assertOk()->assertJsonPath('data.location_room','301');
        Sanctum::actingAs($this->student('two'));
        $this->getJson('/api/v1/issues/'.$id)->assertForbidden();
    }

    public function test_invalid_or_forged_input_is_rejected(): void
    {
        Sanctum::actingAs($this->student());
        foreach (['title'=>'','priority'=>'urgent','category_id'=>999,'reporter_id'=>55,'status'=>'closed'] as $field=>$value) {
            $this->postJson('/api/v1/issues',[$field=>$value]+$this->report())->assertUnprocessable();
        }
        $this->assertDatabaseCount('issues',0);
    }

    public function test_disabled_student_cannot_submit(): void
    {
        $student = $this->student();
        $student->status = 'disabled';
        $student->save();
        Sanctum::actingAs($student);
        $this->postJson('/api/v1/issues',$this->report())->assertForbidden();
    }

    public function test_session_login(): void
    {
        $student = $this->student();
        $password = bin2hex(random_bytes(16));
        $student->update(['password'=>$password]);
        $this->postJson('/api/v1/login',['email'=>$student->email,'password'=>$password])->assertNoContent();
        $this->assertAuthenticatedAs($student,'web');
        $this->postJson('/api/v1/logout')->assertNoContent();
        $this->assertGuest('web');
    }
}
