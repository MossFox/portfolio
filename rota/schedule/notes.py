
# Version 1
def create_rota(request):
    staff = Staff.objects.filter()
    for person in staff:
        contr_check(person)

    order_list = prio_high + prio_med + prio_low
    for number in week_number:
        weekNum = f"week{number}"
        for day in days:
            #Get all the scheduled shifts on the day
            schedule = Schedule.objects.filter(day=day)
            for shift in schedule:
                rota_check = Rota.objects.filter(slot=shift, weekNum=weekNum)
                if not rota_check:
                    for person in order_list:
                        try:
                            hours_check = Total.objects.get(staff=person, weekNum=weekNum)                    
                            check = hours_check.total
                        except ObjectDoesNotExist:
                            check = 0
                        contr = person.contract
                        overtime_check = shift.total_h + check
                        #add to staff the option to do overtime
                        if check > contr and person.contract != 0 or overtime_check > contr and person.contract != 0:
                            continue
                        pup = shift.pup                    
                        match_result= match_test(request, person, pup)
                        if match_result == False:
                            continue
                        free = available_check(person, day, shift, weekNum)
                        if match_result == True and free == True:
                            shift_cover, created = Rota.objects.get_or_create(slot=shift, staff=person, weekNum = weekNum)
                            total, created = Total.objects.get_or_create(staff=person, weekNum=weekNum)
                            total.total += shift.total_h
                            total.save()
                            shift_cover.save()
    print("clear")
    order_list = []
    return redirect("index")



class Schedule(models.Model):

    day = models.CharField(max_length=25)
    start_time = models.IntegerField(default = 0)
    end_time = models.IntegerField(default = 0)
    total_h = models.IntegerField(default = 0)
    pup = models.ForeignKey(Pup, on_delete=models.CASCADE)

    def __str__(self):
        return f"On {self.day}@{self.start_time}-{self.end_time} shift with {self.pup.name}"
    

class Rota(models.Model):
    weekNum = models.CharField(max_length=25, default = "none")
    slot = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True) #Sets the value to None
    
    def __str__(self):
        return f"{self.weekNum}: On {self.slot.day}@{self.slot.start_time}-{self.slot.end_time} {self.staff.name} is working with {self.slot.pup.name}"
    

