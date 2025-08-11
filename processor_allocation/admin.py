from django.contrib import admin
from .models import Allocation, Supervisor, EnhancedAllocation

@admin.register(Supervisor)
class SupervisorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

@admin.register(Allocation)
class AllocationAdmin(admin.ModelAdmin):
    list_display = (
        "batchCode", "processorName", "task", "weightAllocated",
        "weightReturned", "startTime", "endTime", "supervisorName", "status"
    )
    list_filter = ("status", "supervisorName", "processorName")
    search_fields = ("batchCode", "task")
    ordering = ("-startTime",)
    date_hierarchy = "startTime"


@admin.register(EnhancedAllocation)
class EnhancedAllocationAdmin(admin.ModelAdmin):
    list_display = (
        "allocation", "rawMaterialCost", "shellCost",
        "kernelWeight", "shellWeight",
        "total_cost_display", "actual_weight_display",
        "cost_per_kg_display", "allocated_percentage_display", "unused_weight_display",
    )
    readonly_fields = (
        "total_cost_display", "actual_weight_display",
        "cost_per_kg_display", "allocated_percentage_display", "unused_weight_display",
    )
    search_fields = ("allocation__batchCode",)
    list_select_related = ("allocation",)

    def total_cost_display(self, obj):
        return round((obj.rawMaterialCost or 0) + (obj.shellCost or 0), 2)

    def actual_weight_display(self, obj):
        return round((obj.kernelWeight or 0) + (obj.shellWeight or 0), 2)

    def cost_per_kg_display(self, obj):
        return round(self.total_cost_display(obj) / obj.kernelWeight, 2) if obj.kernelWeight else 0

    def allocated_percentage_display(self, obj):
        allocated = obj.allocation.weightAllocated or 0
        return round((obj.kernelWeight / allocated) * 100, 2) if allocated else 0

    def unused_weight_display(self, obj):
        allocated = obj.allocation.weightAllocated or 0
        return round(allocated - self.actual_weight_display(obj), 2)