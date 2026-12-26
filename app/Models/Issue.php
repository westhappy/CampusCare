<?php
namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\SoftDeletes;

class Issue extends Model
{
    use SoftDeletes;

    protected $fillable = ['title', 'description', 'category_id', 'priority', 'location_building', 'location_floor', 'location_room'];

    public function reporter()
    {
        return $this->belongsTo(User::class, 'reporter_id');
    }
}
