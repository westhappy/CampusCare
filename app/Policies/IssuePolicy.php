<?php
namespace App\Policies;

use App\Models\Issue;
use App\Models\User;

class IssuePolicy
{
    public function create(User $user): bool
    {
        return $user->status === 'active' && $user->role === 'student';
    }

    public function view(User $user, Issue $issue): bool
    {
        return $user->status === 'active' && match ($user->role) {
            'admin' => true,
            'staff' => $user->id === $issue->assigned_to,
            'student' => $user->id === $issue->reporter_id,
            default => false,
        };
    }
}
