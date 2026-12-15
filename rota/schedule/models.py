from django.db import models
from django.core.exceptions import ValidationError

# Create your models here.

class G_pref(models.Model):

    type = models.CharField(max_length=25)
   
    def __str__(self):
        return f"<{self.type}>"

class Pup(models.Model):

    name = models.CharField(max_length=25)
    total_h = models.IntegerField()
    walk = models.BooleanField(default=False)
    bath = models.BooleanField(default=False)
    feed = models.BooleanField(default=False)
    pref = models.ForeignKey(G_pref, on_delete=models.CASCADE)
   
    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"<Pup {self.name}>"
    

class Staff(models.Model):

    name = models.CharField(max_length=25)
    contract = models.IntegerField()
    gender = models.CharField(max_length=25)
    weekend_on1 = models.IntegerField(null=True, blank=True)
    weekend_on2 = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"<{self.name}'s details>"

class Unavailable(models.Model):

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    day = models.CharField(max_length=25)

    def __str__(self):
        return f"<{self.staff.name}'s availability>"
    
# Schedule set up reflecting what shifts are available on what day and with which pup
class Schedule(models.Model):

    day = models.CharField(max_length=25)
    start_time = models.IntegerField(default = 0)
    end_time = models.IntegerField(default = 0)
    total_h = models.IntegerField(default = 0)
    pup = models.ForeignKey(Pup, on_delete=models.CASCADE)
    flexible = models.BooleanField(default=False)

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return f"{self.day}@{self.start_time}-{self.end_time} shift with {self.pup.name}"

# Rota generated if staff can work with said pup
class Rota(models.Model):
    weekNum = models.CharField(max_length=25, default = "none")
    #this will be changed to Assigned shift
    slot = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True) #Sets the value to None
    clash = models.BooleanField(default=False)
    start_time = models.IntegerField(default = 0)
    end_time = models.IntegerField(default = 0)
    
    def __str__(self):
        return f"{self.weekNum}: {self.slot.day}@{self.slot.start_time}-{self.slot.end_time} {self.staff.name} is working with {self.slot.pup.name}"
    

class Match(models.Model):

    pup = models.ForeignKey(Pup, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    can_work = models.BooleanField(default=False)
    score = models.IntegerField(default=0)

    def __str__(self):
        return f"<{self.staff.name} / {self.pup.name} = {self.can_work}>"

class Total(models.Model):
    weekNum = models.CharField(max_length=25, default = "none")
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    total = models.IntegerField(default = 0)
    @property
    def difference(self):
        return self.total - self.staff.contract 

    def __str__(self):
        return f"{self.weekNum}: {self.staff.name}'s total is {self.total}"

class PupTotal(models.Model):
    weekNum = models.CharField(max_length=25, default = "none")
    pup = models.ForeignKey(Pup, on_delete=models.CASCADE)
    total = models.IntegerField(default = 0)
    @property
    def difference(self):
        return self.total - self.pup.total_h 
    
    def __str__(self):
        return f"{self.weekNum}: {self.pup.name}'s total is {self.total}"

class Shifts(models.Model):
    name = models.CharField(max_length=25, default = "none")
    shifts = models.ManyToManyField(Schedule)
    day = models.CharField(max_length=25)
    end_day = models.CharField(max_length=25, default = "Null")
    total = models.IntegerField(default = 0)
    gender = models.ForeignKey(G_pref, on_delete=models.CASCADE, blank=True, null=True)
    rotation = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} shift on {self.day}"

class AssignedShift(models.Model):
    weekNum = models.CharField(max_length=25, default = "none")
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True) #Sets the value to None
    slot = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    start_time = models.IntegerField(default= 0)
    end_time = models.IntegerField(default = 0)
    clash = models.BooleanField(default=False)
    #moved = models.IntegerField(default=0)


    def __str__(self):
        return f"{self.weekNum} - {self.slot.day}: {self.slot.pup.name}:{self.slot.start_time} - {self.slot.end_time} is flexible = {self.slot.flexible} Suggested time: {self.start_time} - {self.end_time}"

class Block_Match(models.Model):
    block = models.ForeignKey(Shifts, on_delete=models.CASCADE, blank=True, null=True)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, blank=True, null=True)
    preference = models.CharField(max_length=25, default = "none")
    key_shift = models.BooleanField(default=False)
    block_match = models.BooleanField(default=False)
    score = models.IntegerField(default = 0)


    def __str__(self):
        return f"{self.staff.name} score for {self.block.name} is {self.score}"
    class Meta:
        unique_together = ('staff', 'block')  # Enforces one entry per pair
    
    def clean(self):
        if Block_Match.objects.filter(staff=self.staff, block=self.block).exclude(pk=self.pk).exists():
            raise ValidationError("This staff/block combination already exists.")
        
class Overtime(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, blank=True, null=True)
    weekNum = models.CharField(max_length=25, default = "none")
    total = models.IntegerField(default = 0)

    def __str__(self):
        return f"{self.staff.name} overtime for {self.weekNum} is {self.total}"