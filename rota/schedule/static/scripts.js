console.log("scripts.js loadedd");

function add_pup() { 
    document.querySelector('#add_p').addEventListener('click', (event) => {
        event.stopPropagation();
        document.querySelectorAll('#p_box').forEach(popup => {
            popup.style.display = 'block';
            console.log("HERE");
            let check = document.getElementById ('new_pup')
            console.log(check)
            if (check === null) {

                let form = document.createElement('form');
                form.id = "new_pup"

                let new_pup_label = document.createElement('label');
                new_pup_label.for = "new_dog";
                new_pup_label.innerHTML = "Enter new pup name: "
                form.append(new_pup_label)

                let new_name = document.createElement('input')
                new_name.type = "text"
                new_name.id = "new_name"

                form.append(new_name)
                break_point(form)

                let total_h_label = document.createElement('label');
                total_h_label.for = "total_h";
                total_h_label.innerHTML = "Enter total hours: "
                form.append(total_h_label)

                let total_h = document.createElement('input')
                total_h.type = "number"
                total_h.id = "total_h"
                total_h.max = "168"
                total_h.min = "0"
                form.append(total_h)
                break_point(form)

                let walk_label = document.createElement('label');
                walk_label.for = "walk";
                walk_label.innerHTML = "Walk: "
                form.append(walk_label)

                let walk = document.createElement('input'); 
                walk.type = 'checkbox';
                walk.id = `walk`;
                walk.name = 'walk';
                walk.value = 'False';
                form.append(walk)
                break_point(form)

                let bath_label = document.createElement('label');
                bath_label.for = "bath";
                bath_label.innerHTML = "Bath: "
                form.append(bath_label)

                let bath = document.createElement('input'); 
                bath.type = 'checkbox';
                bath.id = `bath`;
                bath.name = 'bath';
                bath.value = 'False';
                form.append(bath)
                break_point(form)

                let feed_label = document.createElement('label');
                feed_label.for = "feed";
                feed_label.innerHTML = "Feed: "
                form.append(feed_label)

                let feed = document.createElement('input'); 
                feed.type = 'checkbox';
                feed.id = `feed`;
                feed.name = 'feed';
                feed.value = 'False';
                form.append(feed)
                break_point(form)

                let preference_label = document.createElement('label');
                preference_label.for = "preference";
                preference_label.innerHTML = "Preference: "
                form.append(preference_label)

                let s_pref = document.createElement('select')
                s_pref.id = "s_pref"
                form.append(s_pref)
                // Change to a request to server
                fetch('/get_pref', {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                })
                .then(Response => Response.json())
                .then(data => {
                    let text = ""; 
                    let option = document.createElement('option')
                    option.innerHTML = "Preference"
                    s_pref.append(option)
                    for (let i = 0; i < data.length; i++) {
                        text += data[i];
                        let option = document.createElement('option')
                        option.innerHTML = data[i].type
                        s_pref.append(option)
                    }
                    popup.append(form)
                })

                console.log("PUP!")

                break_point(form)

                let p_button = document.createElement('button');
                p_button.type = "submit"
                p_button.innerHTML = "Submit"
                p_button.id = "schedule_submit"
                form.append(p_button)

                p_button.addEventListener('click', function(event) {
                    event.preventDefault();
                    event.stopPropagation();
                
                    // Collect values
                    let new_name = document.getElementById('new_name').value;
                    let total_h = document.getElementById('total_h').value;
                    let walk = document.getElementById('walk').checked ? 'true' : 'false';
                    let bath = document.getElementById('bath').checked ? 'true' : 'false';
                    let feed = document.getElementById('feed').checked ? 'true' : 'false';
                    let pref = document.getElementById('s_pref').value;
                
                    // Submit POST with JSON
                    fetch(`/create_pup/${new_name}/${total_h}/${walk}/${bath}/${feed}/${pref}`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({})
                    })
                    .then(response => response.json())
                    .then(data => {
                        alert('New pup submitted');
                        location.reload();
                    })
                    .catch((error) => {
                        console.error('Error:', error);
                    });
                });
            }  
        });
    })
}

function add_staff() { 
    document.querySelector('#add_staff').addEventListener('click', (event) => {
        event.stopPropagation();
        document.querySelectorAll('#staff_box').forEach(popup => {
            popup.style.display = 'block';
            let check = document.getElementById ('new_staff')
            console.log(check)
            if (check === null) {

                let form = document.createElement('form');
                form.id = "new_staff"

                let new_staff_label = document.createElement('label');
                new_staff_label.for = "new_staff";
                new_staff_label.innerHTML = "Enter new staff name: "
                form.append(new_staff_label)

                let name = document.createElement('input')
                name.type = "text"
                name.id = "new_name"
                form.append(name)
                break_point(form)

                let contract_label = document.createElement('label');
                contract_label.for = "total_h";
                contract_label.innerHTML = "Enter contract hours: "
                form.append(contract_label)

                let contract = document.createElement('input')
                contract.type = "number"
                contract.id = "contract"
                contract.max = "40"
                contract.min = "0"
                form.append(contract)
                break_point(form)

                let gender_label = document.createElement('label');
                gender_label.for = "preference";
                gender_label.innerHTML = "Gender: "
                form.append(gender_label)

                let gender = document.createElement('select')
                gender.id = "gender"
                form.append(gender)
                // Change to a request to server
                fetch('/get_pref', {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                })
                .then(Response => Response.json())
                .then(data => {
                    let text = ""; 
                    let option = document.createElement('option')
                    option.innerHTML = "Gender"
                    gender.append(option)
                    for (let i = 0; i < data.length; i++) {
                        text += data[i];
                        let option = document.createElement('option')
                        option.innerHTML = data[i].type
                        gender.append(option)
                    }
                    popup.append(form)
                })
                break_point(form)

                let weekend_on1_label = document.createElement('label');
                weekend_on1_label.for = "weekend_on1";
                weekend_on1_label.innerHTML = "Works on weekend: "
                form.append(weekend_on1_label)

                let weekend_on1 = document.createElement('input')
                weekend_on1.type = "number"
                weekend_on1.id = "weekend_on1"
                weekend_on1.max = "4"
                weekend_on1.min = "0"
                form.append(weekend_on1)
                break_point(form)

                let weekend_on2_label = document.createElement('label');
                weekend_on2_label.for = "weekend_on2";
                weekend_on2_label.innerHTML = "Works on weekend: "
                form.append(weekend_on2_label)

                let weekend_on2 = document.createElement('input')
                weekend_on2.type = "number"
                weekend_on2.id = "weekend_on2"
                weekend_on2.max = "4"
                weekend_on2.min = "0"
                form.append(weekend_on2)
                break_point(form)

                let s_button = document.createElement('button');
                s_button.type = "submit"
                s_button.innerHTML = "Submit"
                s_button.id = "staff_submit"
                form.append(s_button)

                s_button.addEventListener('click', function(event) {
                    event.preventDefault();
                    event.stopPropagation();
                
                    // Collect values
                    let name = document.getElementById('new_name').value;
                    let contract = document.getElementById('contract').value;
                    let gender = document.getElementById('gender').value;
                    let weekend_on1 = document.getElementById('weekend_on1').value;
                    let weekend_on2 = document.getElementById('weekend_on2').value;

                    // Submit POST with JSON
                    fetch(`/create_staff/${name}/${contract}/${gender}/${weekend_on1}/${weekend_on2}`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({})
                    })
                    .then(response => response.json())
                    .then(data => {
                        alert('New Staff submitted');
                        location.reload();
                    })
                    .catch((error) => {
                        console.error('Error:', error);
                    });
                });
            }  
        });
    })
}


function add_schedule() {
    document.querySelector('#add_s').addEventListener('click', (event) => {
        console.log("TEST")
        event.stopPropagation();
        document.querySelectorAll('#s_box').forEach(popup => {
            popup.style.display = 'block';
            console.log("HERE");
            let check = document.getElementById ('schedule')
            console.log(check)
            if (check === null) {
                let form = document.createElement('form');
                form.id = "schedule"
                let pup_label = document.createElement('label');
                pup_label.for = "dog";
                pup_label.innerHTML = "Choose the pup: "
                form.append(pup_label)
                let s_pup = document.createElement('select')
                s_pup.id = "pup_choice"
                form.append(s_pup)
                // Change to a request to server
                fetch('/get_pups', {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                })
                .then(Response => Response.json())
                .then(data => {
                    let text = ""; 
                    let option = document.createElement('option')
                    option.innerHTML = "Pup name"
                    s_pup.append(option)
                    for (let i = 0; i < data.length; i++) {
                        text += data[i];
                        let option = document.createElement('option')
                        option.innerHTML = data[i].name
                        s_pup.append(option)
                    }
                    popup.append(form)
                })
                
                break_point(form)
                const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

                    let day_label = document.createElement('label');
                    day_label.innerHTML = "Choose the days: ";
                    form.append(day_label);

                    let checkboxContainer = document.createElement('div');
                    checkboxContainer.id = "day_checkboxes";

                    for (let i = 0; i < days.length; i++) {
                        let checkbox = document.createElement('input');
                        checkbox.type = 'checkbox';
                        checkbox.id = `day_${days[i]}`;
                        checkbox.name = 'day';
                        checkbox.value = days[i];

                        let label = document.createElement('label');
                        label.htmlFor = checkbox.id;
                        label.innerText = days[i];

                        checkboxContainer.appendChild(checkbox);
                        checkboxContainer.appendChild(label);
                    }

                    form.append(checkboxContainer);

                break_point(form)
                let start_label = document.createElement('label');
                start_label.for = "start";
                start_label.innerHTML = "Choose start time: "
                form.append(start_label)
                
                let s_start = document.createElement('input')
                s_start.type = "number"
                s_start.id = "start_time"
                s_start.max = "24"
                s_start.min = "0"
                form.append(s_start)

                break_point(form)
                let end_label = document.createElement('label');
                end_label.for = "end";
                end_label.innerHTML = "Choose finish time: "
                form.append(end_label)

                let s_end = document.createElement('input')
                s_end.type = "number"
                s_end.id = "end_time"
                s_end.max = "24"
                s_end.min = "0"
                form.append(s_end)

                compare(s_start, s_end)

                break_point(form)

                let label = document.createElement('label');
                label.innerText = "Flexible";
                form.append(label)

                let flexible_checkbox = document.createElement('input'); 
                flexible_checkbox.type = 'checkbox';
                flexible_checkbox.id = `flexible`;
                flexible_checkbox.name = 'flexible';
                flexible_checkbox.value = 'False';
                form.append(flexible_checkbox)

                break_point(form)

                let button = document.createElement('button');
                button.type = "submit"
                button.innerHTML = "Submit"
                button.id = "schedule_submit"
                form.append(button)

                button.addEventListener('click', function(event) {
                    event.preventDefault();
                    event.stopPropagation();
                
                    // Collect values
                    let days = Array.from(document.querySelectorAll('input[name="day"]:checked'))
                        .map(cb => cb.value)
                        .join(',');
                    let pup = document.getElementById('pup_choice').value;
                    let start = document.getElementById('start_time').value;
                    let end = document.getElementById('end_time').value;
                    let flexible = document.getElementById('flexible').checked ? 'true' : 'false';
                        
                
                    // Submit POST with JSON
                    fetch(`/create_schedule/${days}/${pup}/${start}/${end}/${flexible}`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken')
                        },
                        body: JSON.stringify({})
                    })
                    .then(response => response.json())
                    .then(data => {
                        alert('New schedule submitted');
                        location.reload();
                    })
                    .catch((error) => {
                        console.error('Error:', error);
                    });
                });
            }
        });
    })
}

function pop_pop() {
    document.addEventListener('click', function(event) {
        const box = document.querySelector('#s_box')
        if (box !== event.target && box.style.display === 'block' && !box.contains(event.target)) {
            box.style.display = 'none';
            console.log("Schedule popped")
        }
    })

    document.addEventListener('click', function(event) {
        const box = document.querySelector('#p_box')
        if (box !== event.target && box.style.display === 'block' && !box.contains(event.target)) {
            box.style.display = 'none';
            console.log("Pup popped")
        }
    })

    document.addEventListener('click', function(event) {
        const box = document.querySelector('#staff_box')
        if (box !== event.target && box.style.display === 'block' && !box.contains(event.target)) {
            box.style.display = 'none';
            console.log("Staff popped")
        }
    })


}

function break_point(form) {
    const break_point = document.createElement('br');
    form.append(break_point)
}

function compare(s_start, s_end) {
    let timeout;

    s_end.addEventListener('input', function() {
        clearTimeout(timeout); // clear previous timer
        timeout = setTimeout(() => {
            if (parseInt(s_start.value) > parseInt(s_end.value)) {
                console.log("MISTAKE");
                alert("Start time can't be after the end time!");
            } else if (parseInt(s_start.value) === parseInt(s_end.value)) {
                console.log("MISTAKE2");
                alert("Start time can't be the same as the end time!");
            } else if (parseInt(s_end.value) > 24 || parseInt(s_end.value) < 0) {
                alert("Incorrect End time");
            }
        }, 500); // 500ms delay after user stops typing
    });

    s_start.addEventListener('input', function() {
        clearTimeout(timeout); // clear previous timer
        timeout = setTimeout(() => {
            if (parseInt(s_start.value) > 24 || parseInt(s_start.value) < 0) {
                alert("Incorrect Start time");
            }
        }, 500); // 500ms delay after user stops typing
    });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function drag() {
    // Clear previous listeners (to prevent duplicates)
    document.querySelectorAll('[draggable="true"]').forEach(item => {
        item.removeEventListener('dragstart', handleDragStart);
        item.addEventListener('dragstart', handleDragStart);
    });

    document.querySelectorAll('.dropzone').forEach(zone => {
        zone.removeEventListener('dragover', handleDragOver);
        zone.removeEventListener('drop', handleDrop);
        
        zone.addEventListener('dragover', handleDragOver);
        zone.addEventListener('drop', handleDrop);
    });

    // creates a pocket of data (shiftId from the dataset in html) for transfer and sets i to text/plain
    function handleDragStart(e) {
        e.dataTransfer.setData('text/plain', e.target.dataset.shiftId);
    }

    function handleDragOver(e) {
        e.preventDefault(); // Necessary to allow drop
    }

    function handleDrop(e) {
        e.preventDefault();

        const dropzone = e.currentTarget || e.target;
        if (!dropzone) {
            console.error('No dropzone found on drop event');
            alert('Dropzone error');
            return;
        }

        const shiftId = e.dataTransfer.getData('text/plain');
        // finds the original element that was dragged by it's data element (data-shift-id="{shiftId}")
        const shiftElem = document.querySelector(`[data-shift-id="${shiftId}"]`);

        
        if (!shiftElem) {
            alert("Shift element not found.");
            return;
        }

        // gets the day value from the og element
        const shiftDay = shiftElem.dataset.day;
        // gets the day value of the dropzone element
        const dropzoneDay = dropzone.dataset.day;
        // compares them
        if (shiftDay !== dropzoneDay) {
            alert(`You can only drop this shift in the ${shiftDay} column.`);
            return;
        }
        // check if dropzone is the same as the original location
        if (shiftElem.parentElement === dropzone) {
            console.log("No changes needed")
            return;
        }

        // check if the staff and pup can be matched based on preference
        const pupPref = shiftElem.getAttribute('pup-pref')
        const staffGender = `<${dropzone.dataset.staffG}>`;

        console.log(staffGender)
        if (pupPref !== staffGender && pupPref !== "<None>" && staffGender !== "<None>") {
            alert(`This staff can't work with this pup`);
            return;
        }
        //make a fetch post to the backend to update the database
        fetch(`/update_shift/${shiftId}/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({
                staff_id: dropzone.dataset.staffId,
                day: dropzoneDay
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                //appends the dragged element to the dropzone location
                dropzone.appendChild(shiftElem);
                //sorts them in order
                orderEntries(dropzone);
                // reloads the page
                location.reload()
            } else {
                alert("Failed to update shift: " + (data.error || "Unknown error"));
            }
        })
        .catch(err => {
            console.error("Error updating shift:", err);
            alert("Error updating shift. See console.");
        });
        
    }
}


function orderEntries(dropzone) {
    const entries = Array.from(dropzone.querySelectorAll('.entry'));

    entries.sort((a, b) => {
        // Make sure data-start-time exists and parse as int
        const aTime = parseInt(a.dataset.startTime || '0', 10);
        const bTime = parseInt(b.dataset.startTime || '0', 10);
        return aTime - bTime;
    });

    entries.forEach(entry => dropzone.appendChild(entry)); // Re-append in sorted order
}

function sortAllDropzones() {
    document.querySelectorAll('.dropzone').forEach(dropzone => {
        orderEntries(dropzone);
    });
}


function hour_check(data) {
    console.log(data)

}

function enableEdit(cell) {
    cell.classList.add("editing");

    const span = cell.querySelector("span");
    const inputs = cell.querySelectorAll("input, select");

    if (span) span.style.display = "none";

    inputs.forEach(input => {
        input.style.display = "inline-block";
    });

    // Special handling for <select> dropdowns that look like plain text
    const select = cell.querySelector("select");
    if (select && select.previousElementSibling && select.previousElementSibling.tagName === "SPAN") {
        select.style.display = "inline-block";
        select.previousElementSibling.style.display = "none";
    }
}

function enableEdit2(cell) {
    const form = cell.querySelector('form');
    form.dataset.edited = 'true';

    const select = cell.querySelector('select');
    const checkbox = cell.querySelector('input[type="checkbox"]');
    const number = cell.querySelector('input[type="number"]');
    const checkbox_ks = cell.querySelector('input.key-shift');

    const button = cell.querySelector('button');

    if (select) select.style.display = 'inline';
    if (checkbox) checkbox.style.display = 'inline';
    if (number) number.style.display = 'inline';
    if (button) button.style.display = 'inline';
    if (checkbox_ks) checkbox_ks.style.display = 'inline';

    if (select) {
        select.addEventListener('change', function () {
            cell.classList.remove('pref-high', 'pref-medium', 'pref-low');
            if (this.value === 'High') cell.classList.add('pref-high');
            if (this.value === 'Medium') cell.classList.add('pref-medium');
            if (this.value === 'Low') cell.classList.add('pref-low');
        });
    }
}

    // Calculate total hours and update the total_h input for each schedule row
function setupAutoTotalHours(itemId) {
    const startInput = document.getElementById(`start_time_${itemId}`);
    const endInput = document.getElementById(`end_time_${itemId}`);
    const totalInput = document.getElementById(`total_h_${itemId}`);

    if (!startInput || !endInput || !totalInput) return;

    function updateTotal() {
        const start = parseInt(startInput.value) || 0;
        const end = parseInt(endInput.value) || 0;
        const diff = end - start;
        totalInput.value = diff >= 0 ? diff : 0;
    }

    startInput.addEventListener('input', updateTotal);
    endInput.addEventListener('input', updateTotal);
}