<?php
use App\Models\Issue;
use App\Http\Requests\ReportRequest;
use App\Http\Resources\IssueResource;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Gate;
use Illuminate\Support\Facades\Route;
use Illuminate\Http\Request;

Route::prefix('v1')->middleware('throttle:api')->group(function () {
    Route::middleware('auth:sanctum')->group(function () {
        Route::get('/me', fn (Request $request) => $request->user()->only(['id','name','role']));
        Route::get('/categories', fn () => DB::table('categories')->where('is_active',true)->get(['id','name']));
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
            return new IssueResource($issue);
        })->whereNumber('issue');
    });
});
