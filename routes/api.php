<?php
use App\Models\Issue;
use App\Http\Controllers\AccountController;
use App\Http\Controllers\IssueController;
use App\Http\Resources\IssueResource;

use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Gate;
use Illuminate\Support\Facades\Route;
use Illuminate\Http\Request;

Route::prefix('v1')->middleware('throttle:api')->group(function () {
    Route::middleware(['auth:sanctum', \App\Http\Middleware\ActiveAccount::class])->group(function () {
        Route::get('/me', [AccountController::class, 'show']);
        Route::patch('/me', [AccountController::class, 'update']);
        Route::get('/departments', fn () => DB::table('departments')->orderBy('name')->get(['id', 'name']));
        Route::get('/students', [AccountController::class, 'students']);
        Route::patch('/students/{id}', [AccountController::class, 'review'])->whereNumber('id');
        Route::get('/categories', fn () => DB::table('categories')->where('is_active',true)->get(['id','name']));
        Route::get("/issues", \App\Http\Controllers\ListIssuesController::class);
        Route::post('/issues', [IssueController::class, 'store']);
        Route::put('/issues/{issue}', [IssueController::class, 'update'])->whereNumber('issue');
        Route::delete('/issues/{issue}', [IssueController::class, 'destroy'])->whereNumber('issue');
        Route::get('/issues/{issue}/photos/{attachment}', [IssueController::class, 'photo'])
            ->whereNumber(['issue', 'attachment'])->middleware('signed:relative')->name('issues.photo');
        Route::get('/issues/{issue}', function (Issue $issue) {
            Gate::authorize('view',$issue);
            $issue->load(["attachments", "history"  => fn ($query) => $query->select("id", "issue_id", "new_status", "created_at")->orderBy("id")]);
            return new IssueResource($issue);
        })->whereNumber('issue');
    });
});
