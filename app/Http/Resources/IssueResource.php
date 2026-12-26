<?php
namespace App\Http\Resources;

use Illuminate\Http\Resources\Json\JsonResource;

class IssueResource extends JsonResource
{
    public function toArray($request): array
    {
        return $this->resource->only(['id','title','description','category_id','priority','status','reporter_id','location_building','location_floor','location_room','created_at']) + [
            'history' => $this->whenLoaded('history', fn () => $this->history->map->only(['new_status', 'created_at'])),
        ];
    }
}
