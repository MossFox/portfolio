from django.shortcuts import render, redirect
from .models import G_pref, Pup, Block_Match, Staff, Overtime, Unavailable, Schedule, Match, AssignedShift, Rota, Total, Shifts, PupTotal
from django.core.exceptions import ObjectDoesNotExist
from django.http import HttpResponseRedirect, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from django.urls import reverse
import json



# Create your views here.
display_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
week_number = [1, 2] # add in , 3, 4
order_list = []
prio_high = []
prio_med = []
prio_low = []
rotas = {}
totals = {}
pupTotals = {}

def index(request):
    staff = Staff.objects.filter()
    staff_total = 0
    for s in staff:
        staff_total = s.contract + staff_total

    pup = Pup.objects.filter()
    pup_total = 0
    for p in pup:
        pup_total = p.total_h + pup_total

    #Creates a variable at set week number and stores it in the pre-created dictionaries. 
    for number in week_number:
        rotas[number] = Rota.objects.filter(weekNum=f"week{number}")
        totals[number] = Total.objects.filter(weekNum=f"week{number}")
        pupTotals[number] = PupTotal.objects.filter(weekNum=f"week{number}")

    return render(request, "index.html", {
                "week": week_number,
                "staff_total": staff_total,
                "pup_total": pup_total,
                "staff": staff,
                "pup": pup,
                "rotas": rotas,
                "days": display_days,
                "totals": totals,
                "pup_totals": pupTotals
                })

def schedule_editor(request):
    pups = Pup.objects.all()
    selected_pup_id = request.GET.get("pup")  # Get pup ID from query string
    schedule = []

    if selected_pup_id:
        schedule = list(Schedule.objects.filter(pup_id=selected_pup_id))
        schedule.sort(key=lambda x: (display_days.index(x.day), x.start_time))
    return render(request, "schedule.html", {
        "pups": pups,
        "schedule": schedule,
        "selected_pup_id": selected_pup_id,
        "display_days":display_days
    })


@csrf_exempt
def update_schedule(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'delete':
            schedule.delete()
            return redirect(f'/schedule_editor?pup={schedule.pup.id}')

        elif action == 'save':
            # Process save/update as usual
            schedule.day = request.POST.get('day')
            schedule.start_time = int(request.POST.get('start_time'))
            schedule.end_time = int(request.POST.get('end_time'))
            schedule.total_h = float(request.POST.get('total_h'))
            schedule.flexible = 'flexible' in request.POST
            schedule.save()
            return redirect(f'/schedule_editor?pup={schedule.pup.id}')

    # If GET or other method, maybe redirect or render edit page
    return redirect(f'/schedule_editor?pup={schedule.pup.id}')

@require_POST
def add_schedule(request):
    pup_id = request.POST.get('pup_id')
    day = request.POST.get('day')
    start_time = int(request.POST.get('start_time'))
    end_time = int(request.POST.get('end_time'))
    total_h = float(request.POST.get('total_h'))
    flexible = 'flexible' in request.POST

    # You may want to validate inputs here

    Schedule.objects.create(
        pup_id=pup_id,
        day=day,
        start_time=start_time,
        end_time=end_time,
        total_h=total_h,
        flexible=flexible
    )
    # Redirect back to the schedule editor with the pup selected
    return redirect(f'/schedule_editor?pup={pup_id}')

def match_page(request):
    matches = Match.objects.all()
    pups = Pup.objects.all()
    staff = Staff.objects.all()
    block_match = Block_Match.objects.all()
    shifts = Shifts.objects.all()
    selected_staff = []
    select_st = []
    table_show = []
    match_show = []
    show_match = request.GET.get("show_match")
    if show_match:
        match_show = True
    else:
        match_show = False  

    selected_staff_id= request.GET.get("selected_staff")
    if selected_staff_id:
        selected_staff = Staff.objects.get(id=selected_staff_id)
        select_st = Block_Match.objects.filter(staff=selected_staff)
    show_table_yes= request.GET.get("show_table")
    if show_table_yes:
        table_show = True
    else:
        table_show = False

    # Create a lookup dict: (staff_id, pup_id) => match.match
    match_data = {}
    for match in matches:
        match_data[(match.staff.id, match.pup.id)] = match.can_work 

    return render(request, "match.html", {
        "pup": pups,
        "staff": staff,
        "match_data": match_data,
        "block_match": block_match,
        "shifts": shifts,
        "selected_staff": selected_staff,
        "select_st": select_st,
        "table_show": table_show,
        "match_show":match_show
    })

#Toggles the match from True to False
@csrf_exempt
def toggle_match(request):
    #Gets the information from a post request
    if request.method == 'POST':
        data = json.loads(request.body)
        staff_id = data.get('staff_id')
        pup_id = data.get('pup_id')
        new_value = data.get('new_value')
        #if any of the values are blank - gives an error
        if staff_id is None or pup_id is None or new_value is None:
            return JsonResponse({'status': 'error', 'message': 'Missing data'}, status=400)

        # if there is a object with the values - saves the new value, or creates a new one
        match, created = Match.objects.get_or_create(
            staff_id=staff_id,
            pup_id=pup_id,
            defaults={'can_work': new_value}
        )

        # If the object existed, update the value
        if not created:
            match.can_work = new_value
            match.save()

        return JsonResponse({'status': 'success', 'match': match.can_work})

    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=405)

def edit_block_match(request):
    if request.method == "POST":
        # If bulk flag present
        if request.POST.get("bulk") == "1":
            entries = [k for k in request.POST.keys() if k.startswith("entries-")]
            entry_ids = set(e.split('-')[1] for e in entries)

            for entry_id in entry_ids:
                prefix = f"entries-{entry_id}-"
                bm_id = request.POST.get(prefix + "bm_id")
                staff_id = request.POST.get(prefix + "staff_id")
                block_id = request.POST.get(prefix + "block_id")
                preference = request.POST.get(prefix + "preference")
                match = prefix + "match" in request.POST
                key_shift = prefix + "key_shift" in request.POST
                score = int(request.POST.get(prefix + "score", 0))

                # Same logic as before for update/create
                if bm_id:
                    try:
                        bm = Block_Match.objects.get(id=bm_id)
                        bm.preference = preference
                        bm.block_match = match
                        bm.key_shift = key_shift
                        bm.score = score
                        bm.save()
                    except Block_Match.DoesNotExist:
                        pass
                elif staff_id and block_id:
                    bm, created = Block_Match.objects.get_or_create(staff_id=staff_id, block_id=block_id)
                    bm.preference = preference
                    bm.block_match = match
                    bm.key_shift = key_shift
                    bm.score = score
                    bm.save()

        # Fallback to individual form logic
        else:
            bm_id = request.POST.get("bm_id")
            preference = request.POST.get("preference")
            match = 'match' in request.POST
            key_shift = 'key_shift' in request.POST
            score = int(request.POST.get("score", 0))

            if bm_id:
                bm = Block_Match.objects.get(id=bm_id)
                bm.preference = preference
                bm.block_match = match
                bm.key_shift = key_shift
                bm.score = score
                bm.save()
            else:
                staff_id = request.POST.get("staff_id")
                block_id = request.POST.get("block_id")
                Block_Match.objects.create(
                    staff_id=staff_id,
                    block_id=block_id,
                    preference=preference,
                    block_match=match,
                    key_shift=key_shift,
                    score=score
                )

    return redirect(request.META.get("HTTP_REFERER", "shift_block"))

def shift_block(request):
    selected_day= request.GET.get("selected_day")
    genders = G_pref.objects.all()
    staff = Staff.objects.all
    schedule = []
    shifts_block = []
    
    if selected_day:
        schedule = list(Schedule.objects.filter(day=selected_day))
        shifts_block = list(Shifts.objects.filter(day=selected_day))
        schedule.sort(key=lambda x: (display_days.index(x.day), x.start_time))


    return render(request, "shift_block.html", {
        "genders": genders,
        "days": display_days,
        "schedule": schedule,
        "selected_day": selected_day,
        "shifts_block": shifts_block,
    })

def get_previous_day(request, selected_day):
    if request.method == "POST":
        action = request.POST.get('action')
        index = display_days.index(selected_day)

        if action == "previous":
            new_index = (index - 1) % len(display_days)
        elif action == "next":
            new_index = (index + 1) % len(display_days)
        else:
            new_index = index 

        new_day = display_days[new_index]
        return redirect(f"{reverse('shift_block')}?selected_day={new_day}")

    return redirect('shift_block')

def shift_block_edit(request):
    selected_day = None
    if request.method == 'POST':
        action = request.POST.get('action')
        selected_day = request.POST.get('selected_day')
        if action == "combine":
            selected_ids = request.POST.getlist('selected_shifts')
            new_name = request.POST.get('new_name')
            gender_id = request.POST.get('gender')

            if selected_ids:
                schedules = Schedule.objects.filter(id__in=selected_ids)
                total = sum([s.total_h for s in schedules]) 

                new_shift_block = Shifts.objects.create(
                    name=new_name,
                    total=total,
                    day=selected_day,
                    end_day=selected_day,
                    gender=G_pref.objects.get(id=gender_id) if gender_id else None
                )

                new_shift_block.shifts.set(schedules)
                return HttpResponseRedirect(f"{reverse('shift_block')}?selected_day={selected_day}")

        elif action == "delete":
            block_id = request.POST.get('block')
            block = get_object_or_404(Shifts, id=block_id)
            block.delete()
            return HttpResponseRedirect(f"{reverse('shift_block')}?selected_day={selected_day}")

        elif action.startswith("save_"):
            shift_id = action.split("_")[1]
            start_time = int(request.POST.get(f"start_time_{shift_id}"))
            end_time = int(request.POST.get(f"end_time_{shift_id}"))
            flexible = request.POST.get(f"flexible_{shift_id}") == "on"
            schedule = Schedule.objects.get(id=shift_id)
            pref_id = request.POST.get(f"preference_{shift_id}")
            if pref_id:
                gender = G_pref.objects.get(id=pref_id)
                schedule.pup.pref = gender
                schedule.pup.save()

            schedule.start_time = start_time
            schedule.end_time = end_time
            schedule.total_h = end_time - start_time
            schedule.flexible = flexible
            
            schedule.save()

            return HttpResponseRedirect(f"{reverse('shift_block')}?selected_day={selected_day}")


        # fallback if GET or empty post
        print("ERROR")
        return redirect('shift_block')




def clear(request):
    Total.objects.all().update(total=0)
    pup_totals = PupTotal.objects.filter()
    pup_totals.delete()
    Block_Match.objects.all().update(score=0)
    rotas = Rota.objects.filter()
    rotas.delete()
    overtime = Overtime.objects.filter()
    overtime.delete()
    return redirect("index")

def get_pups(request):
    pups = list(Pup.objects.filter().values())
    return JsonResponse(pups, safe=False)

def get_pref(request):
    pref = list(G_pref.objects.filter().values())
    return JsonResponse(pref, safe=False)

def create_schedule(request, days, pup, start, end, flexible):
    if request.method == 'POST':
        #converts flexible into a boolean
        flexible = flexible.lower() == 'true'
        day_list = days.split(',')
        print(f"{day_list} {pup} {start} {end}")
        total_h = end - start
        pupper = Pup.objects.get(name = pup)
        for day in day_list:
            new_schedule, created = Schedule.objects.get_or_create(day=day, start_time=start, end_time = end, pup=pupper, total_h=total_h, flexible=flexible)
            new_schedule.save()
        #Save entries as schedule

        return JsonResponse({'message': 'Schedule received'}, status=200)
    
def create_pup(request, new_name, total_h, walk, bath, feed, pref):
    if request.method == 'POST':
        #converts flexible into a boolean
        walk = walk.lower() == 'true'
        bath = bath.lower() == 'true'
        feed = feed.lower() == 'true'
        pref = G_pref.objects.get(type=pref)
        new_pup, created = Pup.objects.get_or_create(name=new_name, total_h=total_h, walk=walk, bath=bath, feed=feed, pref=pref)
        new_pup.save()

        return JsonResponse({'message': 'New Pup received'}, status=200)
    
def create_staff(request, name, contract, gender, weekend_on1, weekend_on2):
    print("Called create staff")
    if request.method == 'POST':
        new_staff, created = Staff.objects.get_or_create(name=name, contract=contract, gender=gender, weekend_on1=weekend_on1, weekend_on2=weekend_on2)
        new_staff.save()

        return JsonResponse({'message': 'New Staff received'}, status=200)
    
def update_shift(request, shift_id):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            new_staff_id = data.get('staff_id')
            new_day = data.get('day')

            try:
                rota = Rota.objects.get(id=shift_id)
            except Rota.DoesNotExist:
                return JsonResponse({"success": False, "error": "AssignedShift not found."}, status=404)

            schedule = rota.slot
            total_h = schedule.total_h

            old_staff = rota.staff
            new_staff = Staff.objects.get(id=new_staff_id)

            # PupTotal logic
            if new_staff.name == "Unassigned":
                pup_total = PupTotal.objects.get(weekNum=rota.weekNum, pup=rota.slot.pup)
                pup_total.total -= total_h
                pup_total.save()
            elif old_staff.name == "Unassigned":
                pup_total = PupTotal.objects.get(weekNum=rota.weekNum, pup=rota.slot.pup)
                pup_total.total += total_h
                pup_total.save()

            # Assign new staff and day
            rota.staff = new_staff
            if new_day and schedule.day != new_day:
                schedule.day = new_day
                schedule.save()

            rota.save()

            # Total hour adjustments
            if old_staff and old_staff.id != new_staff.id:
                old_total = Total.objects.filter(staff=old_staff, weekNum=rota.weekNum).first()
                if old_total:
                    old_total.total = max(0, old_total.total - total_h)
                    old_total.save()

            new_total, _ = Total.objects.get_or_create(staff=new_staff, weekNum=rota.weekNum)
            new_total.total += total_h
            new_total.save()

            # Clash checks
            clash_check(new_staff, schedule.day, rota.weekNum)
            clash_check_2(old_staff, schedule.day, rota.weekNum)

            return JsonResponse({"success": True})

        except Exception as e:
            print("Error in update_shift:", e)
            return JsonResponse({"success": False, "error": str(e)})
    else:
        return JsonResponse({"success": False, "error": "Invalid method"}, status=405)
    
def clash_check(new_staff, day, weekNum):
    # checks if staff have a shift in Rota that clash
    staff_shifts = AssignedShift.objects.filter(staff=new_staff, weekNum=weekNum, slot__day=day)

    # Clear all existing clash flags first
    for shift in staff_shifts:
        shift.clash = False

    # Compare each pair of shifts
    for i, shift1 in enumerate(staff_shifts):
        for j, shift2 in enumerate(staff_shifts):
            if i >= j:
                continue
            #assignes start1 and end1 their values from the same queryset! So clever! 
            start1, end1 = shift1.slot.start_time, shift1.slot.end_time
            start2, end2 = shift2.slot.start_time, shift2.slot.end_time

            if start1 < end2 and start2 < end1:
                shift1.clash = True
                shift2.clash = True

    for shift in staff_shifts:
        shift.save()

def clash_check_2(old_staff, day, weekNum):
    #checks the old staff clashes
    staff_shifts = AssignedShift.objects.filter(staff=old_staff, weekNum=weekNum, slot__day=day)

    # Clear all existing clash flags first
    for shift in staff_shifts:
        shift.clash = False

    # Compare each pair of shifts
    for i, shift1 in enumerate(staff_shifts):
        for j, shift2 in enumerate(staff_shifts):
            if i >= j:
                continue

            start1, end1 = shift1.slot.start_time, shift1.slot.end_time
            start2, end2 = shift2.slot.start_time, shift2.slot.end_time

            if start1 < end2 and start2 < end1:
                shift1.clash = True
                shift2.clash = True

    for shift in staff_shifts:
        shift.save()

























####ROTA GENERATION ALGORYTHM###
def create_rota(request):
    staff = Staff.objects.filter()
    for person in staff:
        contr_check(person)

    order_list = prio_high + prio_med + prio_low
    new_day_list = []
    #For the week of number
    for number in week_number:
        weekNum = f"week{number}"
        print(f"---------------------------------- Processing {weekNum} ----------------------------")
        # Calculate the scores
        for day in days:
            print(f"Day: {day}")

            #Filter only available staff for the day
            new_day_list = [
                person for person in order_list
                if not day_available_check(person, day)
            ]

            print(new_day_list)
            if not new_day_list:
                print(f"No available staff for {day}")
                continue

            #Get all shift blocks for the day
            shift_blocks_day = Shifts.objects.filter(day=day)

            #For a shift_block in shifts_blocks
            for shift_block in shift_blocks_day:
                print(f"Processing block: {shift_block}")
                for person in new_day_list:
                    score_calc(person, day, weekNum, shift_block, number)
            
            #Assign the highest scoring blocks            
            for shift_block in shift_blocks_day:
                block_assignment_new(shift_block, weekNum, new_day_list, day)
        overtime_tracker(staff, weekNum)
        finalise_rota()
        print(f"{weekNum} DONE")
    order_list = []
    print("FINISHED!!!")
    return redirect("index")

def contr_check(person):
    contract = person.contract
    if contract == 39:
        prio_high.append(person)
    elif contract > 0 and contract < 39:
        prio_med.append(person)
    elif contract == 0:
        prio_low.append(person)
    else:
        print("ERROR NO CONTRACT!!!")
    return 

def score_calc(staff, day, week, shift, number):
    print(f"Calculating score for {staff.name}")
    score = 0
    try:
        total = Total.objects.get(staff=staff, weekNum=week)
    except Total.DoesNotExist:
        total = Total.objects.create(staff=staff, weekNum=week, total=0)
    try:
        block_match = Block_Match.objects.get(block=shift, staff=staff)
    except Block_Match.DoesNotExist:
        block_match = Block_Match.objects.create(block=shift, staff=staff)

    #If staff are fulltime and they are under their contract hours - increase the score
    if staff.contract >= 20 and staff.contract > total.total:
        score += 10
    elif staff.contract == 0:
        score += 5
    elif staff.contract <= total.total:
        print("Staff in overtime")
        score -= 10
    #print(f"score1 {score}")
    #Is staff available
    available = available_check(staff, day, shift, week)
    if available:
        score += 10
    else:
        score = -1000
        print("unavailable")
        return score
    #print(f"score2 {score}")

    #Is staff a match for block
    staff_match = block_match.block_match
    if not staff_match:
        score = -1000
        return score

    #Preference check
    preference = block_match.preference
    if preference == "High":
        score += 30
    elif preference == "Medium":
        score += 15
    elif preference == "Low":
        score+= 0
    else:
        print("Issue with staff/block preference value")
    #print(f"score3 {score}")

    if block_match.key_shift:
        score += 50
    #print(f"score4 {score}")

    #check if staff have enough gap between shifts
    rest_check = rest_time_check(block_match, week)
    if rest_check:
        score += 10
    else:
        score -=50
    #print(f"score5 {score}")

    #is it staffs weekend off
    if day in ["Saturday", "Sunday"]:
        if number not in [staff.weekend_on1, staff.weekend_on2] and staff.weekend_on1 != 0:
            print(f"{staff.name} is not working weekend {number}")
            score -=1000
            return score
        else:
            score +=20
    #print(f"score6 {score}")

    block_match.score = score
    block_match.save()
    #print(f"{staff.name} score for {shift} is {score}")
    return score

def rest_time_check(block_match, week):
    day = block_match.block.day
    staff = block_match.staff
    start_schedule = block_match.block.shifts.order_by('start_time').first() 
    if not start_schedule:
        raise ValueError(f"Shift block '{block_match.block}' has no schedules assigned.")
    start_time = start_schedule.start_time

    index = display_days.index(day)
    prev_index = (index - 1) % len(display_days)  # handles wraparound from Monday -> Sunday

    previous_shift = AssignedShift.objects.filter(staff=staff, weekNum=week, slot__day=display_days[prev_index]).select_related('slot').order_by(
            '-weekNum', '-slot__day', '-end_time'
        ).first()
    
    if not previous_shift:
        return True # No previous shift, so staff rested
    previous_end_time = previous_shift.end_time

    gap = start_time - previous_end_time
    if gap <= 0:
        gap += 24
    
    if gap >= 12:
        return True # More or equal to 12h of rest
    else:
        return False # Less than 12h rest

#Per shift day per shift block assign it to:
def block_assignment_new(shift_block, weekNum, new_day_list, day):
    print(f"assigning {shift_block} on {day}")
    unassigned = Staff.objects.get(name="Unassigned")
    #Check if the block a rotation block and return best staff
    best_staff = rotation_check(shift_block, weekNum, day, new_day_list)
    #Check if best staff and it passes the overtime check
    if best_staff:
        assign_shift(shift_block, best_staff, weekNum)
        return
    #If shift not rotating
    #Calculates the best possible staff
    best_staff, highest_score = score_check(new_day_list, shift_block, day, weekNum)
    # Checks staff with highest score, if score is higher than 0
    if best_staff and highest_score > 0:
        assign_shift(shift_block, best_staff, weekNum)
        return
    
    if not best_staff or highest_score <= 0:
            print(f"Week {weekNum}, Day {day}: No suitable staff found for block '{shift_block.name}', assigning Unassigned.")
                
    for sched in shift_block.shifts.all():
        shift_cover, created = AssignedShift.objects.get_or_create(
            slot=sched,
            weekNum=weekNum,
            defaults={
                'staff': unassigned,
                'start_time': sched.start_time,
                'end_time': sched.end_time,
            }
        )

        if created:
            total, _ = Total.objects.get_or_create(staff=unassigned, weekNum=weekNum)
            total.total += sched.total_h
            total.save()
            shift_cover.save()

#Rotation check - check for next staff with highest score on rotation for the block and assigns them.
def rotation_check(shift_block, weekNum, day, new_day_list):
    if not shift_block.rotation:
        return False  # Not a rotation block
    
    highest_score = float('-inf') 
    #Get highest score for this block from staff in order_list
    for staff in new_day_list:
        try:
            staff_score = Block_Match.objects.get(block=shift_block, staff=staff)
            if staff_score.score > highest_score:
                highest_score = staff_score.score
        except Block_Match.DoesNotExist:
            continue
    high_score_staff = [
        #List comprehension - creates staff entries for bm in queryset
        bm.staff for bm in Block_Match.objects.filter(
            block=shift_block,
            score=highest_score
        )
    ]

    if not high_score_staff:
        return False # No staff available
    print(high_score_staff)
    week = int(weekNum.replace("week", ""))
    if week == 1:
        #Assign shift to first staff on list
        print("----------------------------------------------------------------------------------------------------here-------------------------------------------------------------")
        for staff in high_score_staff:
            if available_check(staff, day, shift_block, weekNum):
                return staff
    else:
        last_week = "week" + f"{week - 1}"
        #get the staff who was on shift last week
        first_shift = shift_block.shifts.first()

        if not first_shift:
            return high_score_staff[0]  # fallback if block has no shifts
        last_assignment = Rota.objects.filter(
            slot=first_shift,
            weekNum=last_week,
            staff__in=high_score_staff
        ).first()
        
        #If there was a person assigned last week
        if last_assignment:
            try:
                #Finds the index of that staff member in the list
                last_index = high_score_staff.index(last_assignment.staff)
                #Loops through all possible options after last_index, again wrapping if needed.
                #This ensures you try every staff member in turn, not just the immediate next one.
                for i in range(1, len(high_score_staff) + 1): # range(start, end) 1 is starting point for calculation, len gets the length and ads 1 - resulting in the end number
                    #gets the next index
                    next_index = (last_index + i) % len(high_score_staff)
                    #checks if the candidate at the next index is available, if so returns them
                    candidate = high_score_staff[next_index]
                    if available_check(candidate, day, shift_block, weekNum):
                        return candidate
                #print("errrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrr")
                return high_score_staff[next_index]
                #if list is shorter than next index
            except ValueError:
                # In case staff no longer in list (e.g., became unavailable)
                #print("oooooooooooooooooooooooooooooooooooooooooooooooooooooorrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrr")
                pass
        #print("tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt")
        for person in high_score_staff:
            if available_check(person, day, shift_block, weekNum):
                return person
    
def assign_shift(shift_block, best_staff, weekNum):
    for sched in shift_block.shifts.all():
        # creates a shift in the rota
        shift_cover, _ = AssignedShift.objects.get_or_create(slot=sched, staff=best_staff, weekNum=weekNum, start_time=sched.start_time, end_time=sched.end_time)

        # Update pup total
        pup_total, _ = PupTotal.objects.get_or_create(pup=sched.pup, weekNum=weekNum)
        pup_total.total += sched.total_h
        pup_total.save()

        shift_cover.save()

    # Update total hours
    total, _ = Total.objects.get_or_create(staff=best_staff, weekNum=weekNum)
    total.total += shift_block.total
    total.save()
    print(f"Shift assigned to {best_staff.name}")

#Gets the best score staff for the block
def score_check(new_day_list, shift_block, day, weekNum):
    best_staff = None
    highest_score = float('-inf') 
    #For staff in the list
    for staff in new_day_list:
        try:
            #Get that staff score for the block
            staff_score = Block_Match.objects.get(block=shift_block, staff=staff)
        except Block_Match.DoesNotExist:
            continue
        #If their score is higher than the highest 
        if staff_score.score > highest_score:
            #Check if they are available
            if available_check(staff, day, shift_block, weekNum):
                try:
                    #get staffs highest scoring blocks for the day
                    staff_day_scores = Block_Match.objects.filter(block__day=day, staff=staff)
                    #order them by highest value
                    top_match = staff_day_scores.order_by("-score").first()
                    if not top_match:
                        continue
                    top_score = top_match.score

                    #get conflicting blocks
                    conflicting_blocks = [
                        bm.block for bm in staff_day_scores
                        if bm.score == top_score and bm.block != shift_block
                    ]
                    #If no conflicting blocks
                    if not conflicting_blocks:
                        highest_score = staff_score.score
                        best_staff = staff
                    else:
                        if others_check(conflicting_blocks, staff, day, weekNum):
                            highest_score = staff_score.score
                            best_staff = staff
                except Block_Match.DoesNotExist:
                    print("No score found")
                    continue
    return best_staff, highest_score

def others_check(conflicting_blocks, staff, day, weekNum):
    for conflicting_block in conflicting_blocks:
        #Find highest scoring staff for the conflicting block
        all_matches = Block_Match.objects.filter(block=conflicting_block)

        #Get best available staff (excluding current staff)
        others_available = [
            bm for bm in all_matches
            if bm.staff != staff and available_check(bm.staff, day, conflicting_block, weekNum)
        ]
        if not others_available:
            # At least one conflicting block can't be covered — return False
            return False

    return bool(others_available)

def available_check(person, day, shifts_block, weekNum):
    # Check if person is unavailable
    day_available_check(person, day)
    if not overtime_check(shifts_block, person, weekNum):
        print(f"PERSON - {person.name} IS IN OVERTIME!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        return False
    # Check if any of the shifts in the block are already assigned
    #for schedule in shifts_block.shifts.all():
        #if AssignedShift.objects.filter(slot=schedule, weekNum=weekNum).exists():
            #print(f"Shift {schedule} already assigned")
            #return False

    # Get start and end time range of the shift block
    block_schedules = shifts_block.shifts.all()
    if not block_schedules:
        print("No schedules = can't assign")
        return False  

    shift_start = block_schedules.order_by('start_time').first().start_time
    shift_end = block_schedules.order_by('-end_time').first().end_time
    # Check for overlapping shifts already assigned to the person
    assigned_slots = AssignedShift.objects.filter(
        staff=person,
        weekNum=weekNum,
        slot__day=day
    ).select_related('slot')
    for assigned in assigned_slots:
        slot = assigned.slot
        if not slot.start_time or not slot.end_time:
            continue
        # Check if there's an overlap
        if not (slot.end_time <= shift_start or slot.start_time >= shift_end):
            #print(f"{slot.end_time} <= {shift_start} or {slot.start_time} >= {shift_end}")
            return False

    return True

def day_available_check(person, day):
    # Check if person is unavailable
    if Unavailable.objects.filter(staff=person, day=day).exists():
        print(f"{person.name} unavailable")
        return False
    

def overtime_check(shift_block, best_staff, weekNum):
    #A get current hours
    current_staff_h = Total.objects.get(staff=best_staff, weekNum = weekNum)
    print(f"current staff total! {current_staff_h.total}")
    #B get assignable shift hours
    shift_h = shift_block.total
    #C get staff contract hours
    contract_h = best_staff.contract
    #if A + B > C +5 then reject staff?
    print(f"current staff total: {current_staff_h.total} + shift total: {shift_h} >= staff contract hours {contract_h} + 3")
    if current_staff_h.total + shift_h >= contract_h + 3:
        return False
    #if not assign shift
    else:
        return True
    

def overtime_tracker(staff, weekNum):
    # For each staff calculates the difference between total hours and contract hours
    for person in staff:
        staff_total = Total.objects.get(staff=person, weekNum = weekNum)
        difference = staff_total.total - person.contract
        Overtime.objects.get_or_create(staff=person, weekNum=weekNum, total=difference)

#  def function_to_account_for_overtime!

def finalise_rota():
    shifts = AssignedShift.objects.filter()
    for shift in shifts:
        weekNum = shift.weekNum
        staff = shift.staff
        slot = shift.slot
        start_time = shift.start_time
        end_time = shift.end_time
        clash = shift.clash

        rota_entry, _ = Rota.objects.get_or_create(weekNum=weekNum, slot=slot, staff=staff, clash=clash, start_time=start_time, end_time=end_time)
        rota_entry.save()
        shift.delete()
    #Clear the scores to be calculated each week / Switched off to check how scores are calculated
    #for block in Block_Match.objects.filter():
        #block.score = 0
        #block.save()










# Current issues: 
# calder and SA shifts aren't fairly distributed
# overtime not considered
# some shifts assignment fine tuning needed











































### Unused functions
def block_assignment(shift_block, weekNum, day, number, order_list):
    unassigned = Staff.objects.get(name="Unassigned")

    for person in order_list:
        # Weekend work check
        if day in ["Saturday", "Sunday"]:
            if number not in [person.weekend_on1, person.weekend_on2] and person.weekend_on1 != 0:
                print(f"{person.name} is not working weekend {number}")
                continue

        # Total hours this week
        try:
            hours_check = Total.objects.get(staff=person, weekNum=weekNum).total
        except ObjectDoesNotExist:
            hours_check = 0

        # Check if assigning this block would exceed contract
        overtime_check = shift_block.total + hours_check
        if person.contract != 0 and overtime_check > person.contract:
            continue

        # Check if all shifts in the block are available and suitable for this person
        all_assignable = True
        for shift in shift_block.shifts.all():
            # Checks if Rota entry exists
            if AssignedShift.objects.filter(slot=shift, weekNum=weekNum).exists():
                all_assignable = False
                break
            if not match_test(staff=person, pup=shift.pup):
                all_assignable = False
                break
            if not staff_match_test(staff=person, pup=shift.pup):
                all_assignable = False
                break
            if not available_check(person, day, shift, weekNum):
                all_assignable = False
                break

        if all_assignable:
            # Assign all shifts in the block
            for shift in shift_block.shifts.all():
                # creates a shift in the rota
                shift_cover, _ = AssignedShift.objects.get_or_create(slot=shift, staff=person, weekNum=weekNum, start_time=shift.start_time, end_time=shift.end_time)

                # Update pup total
                pup_total, _ = PupTotal.objects.get_or_create(pup=shift.pup, weekNum=weekNum)
                pup_total.total += shift.total_h
                pup_total.save()

                shift_cover.save()

            # Update total hours
            total, _ = Total.objects.get_or_create(staff=person, weekNum=weekNum)
            total.total += shift_block.total
            total.save()

            assigned = True
            break

    # If reached here, no one could be assigned the full block
    for shift in shift_block.shifts.all():
        # if couldn't be assigned sets the block to unassignedd in rota
        if not AssignedShift.objects.filter(slot=shift, weekNum=weekNum).exists():
            shift_cover, _ = AssignedShift.objects.get_or_create(slot=shift, staff=unassigned, weekNum=weekNum, start_time=shift.start_time, end_time=shift.end_time)
            total, _ = Total.objects.get_or_create(staff=unassigned, weekNum=weekNum)
            total.total += shift.total_h
            total.save()
            shift_cover.save()

def shift_assignment(shift, weekNum, day, number, order_list):
    #Rota check - is the shift assigned
    if not AssignedShift.objects.filter(slot=shift, weekNum=weekNum).exists():
        unassigned = Staff.objects.get(name="Unassigned")
        for person in order_list:
            if day in ["Saturday", "Sunday"]:
                if number not in [person.weekend_on1, person.weekend_on2] and person.weekend_on1 != 0:
                    print(f"{person.name} is not working weekend {number}")
                    continue
            #Try to get staff hours for that week. f exists set check to the total
            try:
                hours_check = Total.objects.get(staff=person, weekNum=weekNum)
                check = hours_check.total
            #If it doesn't exist set check to 0
            except ObjectDoesNotExist:
                check = 0
            #get staff contract hour number
            contr = person.contract
            #will shift put person in overtime
            overtime_check = shift.total_h + check
            # If staff contract is not equal to 0 and check is greater than contract // overtime is higher than contract - skip staff
            if person.contract != 0 and (check > contr or overtime_check > contr):
                continue
            #Check if staff can work with this pup
            if not staff_match_test(staff=person, pup=shift.pup):
                continue
            #Check if gender is matching
            if not match_test(staff=person, pup=shift.pup):
                continue
            #Check if staff are available
            if not available_check(person, day, shift, weekNum):
                continue

            # Creates Rota instance for the person
            shift_cover, _ = AssignedShift.objects.get_or_create(slot=shift, staff=person, weekNum=weekNum, start_time=shift.start_time, end_time=shift.end_time)
            total, _ = Total.objects.get_or_create(staff=person, weekNum=weekNum)
            pup_total, _ = PupTotal.objects.get_or_create(pup=shift.pup, weekNum=weekNum)
            total.total += shift.total_h
            pup_total.total += shift.total_h
            pup_total.save()
            total.save()
            shift_cover.save()

            #print(f"Assigned {shift} on {day} (week {number}) to {person}")
            return True  # successfully assigned
        #Assign shift to Unassigned
        # creates a rota entry for unassigned
        shift_cover, _ = AssignedShift.objects.get_or_create(slot=shift, staff=unassigned, weekNum=weekNum)
        total, _ = Total.objects.get_or_create(staff=person, weekNum=weekNum)
        total.total += shift.total_h
        total.save()
        shift_cover.save()
        print(f"Skipped {shift} for {person} on {day} due to overtime/availability/mismatch")

def flexible(weekNum, staff):
    #-check if the shift is flexible
    for day in days:
        for person in staff:
            shifts = AssignedShift.objects.filter(weekNum=weekNum, slot__day=day, staff=person).order_by('start_time')
            # counts the shifts amount and if its less or 1, then moves on
            if shifts.count() <= 1:
                continue
            
            #gets a list of flexible shifts
            flexible_shifts = []
            for shift in shifts:
                if shift.slot.flexible:
                    flexible_shifts.append(shift)
            #If no flexible shifts are in the list, moves on
            if not flexible_shifts:
                continue
            i = 0
            number = len(shifts) // 2
            middle_shift = shifts[number]
            early_difference = 0
            late_difference = 0

            for i, shift in enumerate(shifts):
                for flex_shift in flexible_shifts:
                    if shift == flex_shift:
                        if i + 1 < len(shifts):
                            if shift.end_time < shifts[i+1].start_time and i < number:
                                #Earlier shift
                                #Get the diference / if it's more than 1, limit it at 1
                                early_difference = shifts[i+1].start_time - shift.end_time
                                #Limits the move at 1
                                if early_difference >= 1:
                                    early_adjust = 1
                                else:
                                    early_adjust = early_difference
                                    #Move the shift towards the next shift by the difference 
                                    shift.start_time += early_adjust
                                    shift.end_time += early_adjust
                                    shift.save()
                        if i - 1 >= 0:
                            prev_shift = shifts[i - 1]
                            print(f"Comparing Shift {i} with previous shift:")
                            print(f"  Prev ends: {prev_shift.end_time}, Current starts: {shift.start_time}")
                            print(f"  Gap: {shift.start_time - prev_shift.end_time}")
                            if shifts[i-1].end_time < shift.start_time and i > number:
                                #Later shift
                                #Get the difference and move shift towards the previous shift
                                late_difference = shift.start_time - shifts[i-1].end_time
                                if late_difference >= 1:
                                 late_adjust = 1
                                else:
                                    late_adjust = late_difference
                                shift.start_time -= late_adjust
                                shift.end_time -= late_adjust
                                shift.save()
                        if i - 1 >= 0 and i + 1 < len(shifts):
                            if shift == middle_shift:
                                #Get the difference between previous and mid, and next and mid
                                earlier = shift.start_time - shifts[i-1].end_time
                                later = shifts[i+1].start_time - shift.end_time
                                if earlier > later:
                                    #Move the shift to earlier / substract from times
                                    
                                    #Get the diference / if it's more than 1, limit it at 1
                                    early_difference = shifts[i+1].start_time - shift.end_time
                                    #Limits the move at 1
                                    if early_difference >= 1:
                                        early_adjust = 1
                                    else:
                                        early_adjust = early_difference
                                        #Move the shift towards the next shift by the difference 
                                    shift.start_time -= early_adjust
                                    shift.end_time -= early_adjust
                                    shift.save()

                                elif earlier < later:
                                    #Move shift to later / add to times

                                    late_difference = shift.start_time - shifts[i-1].end_time
                                    if late_difference >= 1:
                                        late_adjust = 1
                                    else:
                                        late_adjust = late_difference
                                    shift.start_time += late_adjust
                                    shift.end_time += late_adjust
                                    shift.save()
                                    
                                    
                                elif earlier == later and shifts[i+1] in flexible_shifts:
                                    #Move shift to earlier by earlier difference

                                    #Get the diference / if it's more than 1, limit it at 1
                                    early_difference = shifts[i+1].start_time - shift.end_time
                                    #Limits the move at 1
                                    if early_difference >= 1:
                                        early_adjust = 1
                                    else:
                                        early_adjust = early_difference
                                    #Move the shift towards the next shift by the difference 
                                    shift.start_time -= early_adjust
                                    shift.end_time -= early_adjust
                                    shift.save()

                                else:
                                    print("Issues figuring ut the difference")
                            else:
                                print("Issues moving shifts")
            print("Shifts adjusted")

def match_test(staff, pup):
    if pup.pref.type == staff.gender or pup.pref.type == "None":
        return True
    else:
        return False

def staff_match_test(staff, pup):
    try:
        matched = Match.objects.get(pup=pup, staff=staff)
        if matched.can_work:
            return True
        else:
            return False
    except ObjectDoesNotExist:
        Match.objects.create(staff=staff, pup=pup, can_work=False) 