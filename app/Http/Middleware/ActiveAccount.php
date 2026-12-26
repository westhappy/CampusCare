<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;

class ActiveAccount
{
    public function handle(Request $request, Closure $next)
    {
        $roleChanged = $request->hasSession() && $request->session()->has('signed_role')
            && $request->session()->get('signed_role') !== $request->user()->role;
        if ($request->user()->status !== 'active' || $roleChanged) {
            if ($request->hasSession()) {
                auth('web')->logout();
                $request->session()->invalidate();
                $request->session()->regenerateToken();
            }
            return response()->json(['message' => 'Account unavailable.'], 403);
        }

        if ($request->hasSession() && !$request->session()->has('signed_role')) {
            $request->session()->put('signed_role', $request->user()->role);
        }
        return $next($request);
    }
}
