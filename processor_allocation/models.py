from django.db import models
from processors.models import Processor
from sales_logistics.models import Order
from warehouse.models import Consignment
class Supervisor(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


STATUS_CHOICES = [
    ("allocated", "Allocated"),
    ("in_progress", "In Progress"),
    ("returned", "Returned"),
    ("completed", "Completed"),
]

TASK_CHOICES = [
    ("Grading, Shelling, Dots & Husk Removal, Boiling, Packaging, Drying, Pilling, and Fumigation", "Grading, Shelling, Dots & Husk Removal, Boiling, Packaging, Drying, Pilling, and Fumigation"),

]



class Allocation(models.Model):
    batchCode = models.CharField(max_length=50, unique=True, blank=True)
    processorName = models.ForeignKey(Processor, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True)
    task = models.CharField(max_length=150, choices=TASK_CHOICES, default="grading, shelling, dots&husk removal,boiling, packaging, drying, pilling and fumigation")
    weightAllocated = models.FloatField()
    weightReturned = models.FloatField(null=True, blank=True)
    startTime = models.DateTimeField()
    endTime = models.DateTimeField(null=True, blank=True)
    supervisorName = models.ForeignKey(Supervisor, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="allocated")
    consignment = models.ForeignKey(Consignment, on_delete=models.SET_NULL, null=True, blank= True)

    def __str__(self):
        return f"{self.batchCode} -> {self.processorName}"

    def save(self, *args, **kwargs):
        if not self.batchCode:
            last = Allocation.objects.order_by('-id').first()
            next_number = 1001 if not last else int(last.batchCode) + 1
            self.batchCode = str(next_number)
        super().save(*args, **kwargs)


class EnhancedAllocation(models.Model):
    allocation = models.OneToOneField(Allocation, on_delete=models.CASCADE)

    # Summary
    kernelWeight = models.FloatField(default=0)
    shellWeight = models.FloatField(default=0)
    rawMaterialCost = models.FloatField(default=0)
    shellCost = models.FloatField(default=0)

    # Stage flow
    stage1_input = models.FloatField(default=0)
    stage1_output = models.FloatField(default=0)
    stage1_loss = models.FloatField(default=0)
    stage2_output = models.FloatField(default=0)
    stage2_loss = models.FloatField(default=0)
    stage3_output = models.FloatField(default=0)
    stage3_loss = models.FloatField(default=0)
    stage4_output = models.FloatField(default=0)
    stage4_loss = models.FloatField(default=0)
    stage5_output = models.FloatField(default=0)
    stage5_loss = models.FloatField(default=0)

    # Grades (% and kg)
    grade_W180 = models.FloatField(default=0)
    grade_W180_kg = models.FloatField(default=0)
    grade_W240 = models.FloatField(default=0)
    grade_W240_kg = models.FloatField(default=0)
    grade_W320 = models.FloatField(default=0)
    grade_W320_kg = models.FloatField(default=0)
    grade_BB = models.FloatField(default=0)       # WB
    grade_BB_kg = models.FloatField(default=0)
    grade_LWP1 = models.FloatField(default=0)     # LWP
    grade_LWP1_kg = models.FloatField(default=0)
    grade_LWP2 = models.FloatField(default=0)
    grade_LWP2_kg = models.FloatField(default=0)
    grade_Split = models.FloatField(default=0)    # LWP3
    grade_Split_kg = models.FloatField(default=0)

    # Waste breakdown
    initialWaste = models.FloatField(default=0)
    moistureLoss = models.FloatField(default=0)
    huskWaste = models.FloatField(default=0)
    piecesLoss = models.FloatField(default=0)
    dotsLoss = models.FloatField(default=0)
    waste_kg = models.FloatField(default=0)

    # Finance
    sale_price = models.FloatField(default=0)
    expectedRevenue = models.FloatField(default=0)
    netProfit = models.FloatField(default=0)

    def __str__(self):
        return f"Enhanced for {self.allocation.batchCode}"