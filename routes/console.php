<?php
use Illuminate\Support\Facades\Artisan;
use App\Models\User;

Artisan::command('campus:student {email} {--from-stdin}', function () {
    if (!app()->environment('local') || !filter_var($this->argument('email'), FILTER_VALIDATE_EMAIL)) {
        return 1;
    }
    $password = $this->option('from-stdin') ? trim(fgets(STDIN)) : $this->secret('Choose a local password (12+ characters)');
    if (strlen((string)$password) < 12) {
        return 1;
    }
    $user = new User(['email'=>$this->argument('email'),'name'=>'Demo Student','password'=>$password]);
    $user->status = 'active';
    $user->save();
    $this->info('Local student created.');
});

Artisan::command('campus:demo-admin {--from-stdin} {--staff}', function () {
    if (!app()->environment('local')) {
        return 1;
    }
    $password = $this->option('from-stdin') ? trim(fgets(STDIN)) : $this->secret('Local demo admin password (12+ characters)');
    if (strlen((string) $password) < 12 || strlen($password) > 72) {
        return 1;
    }
    $role = $this->option('staff') ? 'staff' : 'admin';
    $admin = User::where('email', $role.'@example.invalid')->where('role', $role)->firstOrFail();
    $admin->password = $password;
    $admin->save();
    $this->info('Local demo account configured.');
});
