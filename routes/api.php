<?php
use App\Models\Issue;
use App\Http\Controllers\AccountController;
use App\Http\Requests\ReportRequest;
use App\Http\Resources\IssueResource;
use Illuminate\Support\Facades\Auth;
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
        Route::post('/issues', function (ReportRequest $request) {
            return DB::transaction(function () use ($request) {
                $issue = new Issue($request->validated());
                $issue->reporter_id = $request->user()->id;
                $issue->status = 'submitted';
                $issue->save();
                DB::table('issue_history')->insert(['issue_id'=>$issue->id,'changed_by'=>$issue->reporter_id,'new_status'=>'submitted']);
                return (new IssueResource($issue))->response()->setStatusCode(201);
            });
        });
        Route::get('/issues/{issue}', function (Issue $issue) {
            Gate::authorize('view',$issue);
            $issue->load(["history" => fn ($query) => $query->select("id", "issue_id", "new_status", "created_at")->orderBy("id")]);
            return new IssueResource($issue);
        })->whereNumber('issue');
    });
});
