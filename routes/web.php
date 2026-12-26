<?php
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Route;
use Illuminate\Http\Request;

Route::prefix('api/v1')->group(function () {
    Route::post('/login', function (Request $request) {
        $credentials = $request->validate(['email'=>'required|email','password'=>'required|string']);
        if (!Auth::guard('web')->attempt($credentials + ['status'=>'active'])) {
            return response()->json(['message'=>'Sign-in failed.'], 401);
        }
        $request->session()->regenerate();
        return response()->noContent();
    })->middleware('throttle:5,1');

        Route::post('/logout', function (Request $request) {
            Auth::guard('web')->logout();
            $request->session()->invalidate();
            $request->session()->regenerateToken();
            return response()->noContent();
        })->middleware('auth:web');
});
