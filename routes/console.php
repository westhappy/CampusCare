<?php
use Illuminate\Support\Facades\Artisan;
use App\Models\User;

Artisan::command('campus:student {email}', function () {
    if (!app()->environment('local') || !filter_var($this->argument('email'), FILTER_VALIDATE_EMAIL)) {
        return 1;
    }
    $password = $this->secret('Choose a local password (12+ characters)');
    if (strlen((string)$password) < 12) {
        return 1;
    }
    $user = new User(['email'=>$this->argument('email'),'name'=>'Demo Student','password'=>$password]);
    $user->status = 'active';
    $user->save();
    $this->info('Local student created.');
});
