def schedule_decode(chromosome, patients):
    #Initialize dictionaries to keep track of the next available time for each patient and station, and the index of the next operation for each patient
    patient_available = {}
    station_available = {}
    next_operation = {}

    #Initialize the dictionaries for each patient and their next operation 
    for patient_id in patients:
        patient_available[patient_id] = 0
        next_operation[patient_id] = 0

    #Initialize the availability time of each station to zero
    for patient_id in patients:
        for operation in patients[patient_id]:
            station = operation["station"]
            if station not in station_available:
                station_available[station] = 0

    #Store all scheduled operations
    schedule = []

    #Process patients in the specified order by the chromosome
    for patient_id in chromosome:
        #Check whether patient exists in patient data
        if patient_id not in patients:
            raise ValueError(f"Patient ID {patient_id} not found in patients data")

        #Check whether the patient has any operation left to schedule
        if next_operation[patient_id] >= len(patients[patient_id]):
            raise ValueError(f"All operations for patient {patient_id} have already been scheduled")

        #Get the next operation in the patient's required sequence
        operation_index = next_operation[patient_id]
        operation = patients[patient_id][operation_index]

        #Get the station, duration, and their current availability times
        station = operation["station"]
        duration = operation["duration"]
        patient_time = patient_available[patient_id]
        station_time = station_available[station]

        #Determine the earliest time when both patient and station are available
        if patient_time >= station_time:
            start_time = patient_time
        else:
            start_time = station_time

        #Calculate the operation's end time 
        end_time = start_time + duration

        #Add the scheduled operation including the patient ID, station, and its start and end times 
        schedule.append({
            "patient": patient_id,
            "station": station,
            "start_time": start_time,
            "end_time": end_time
        })

        #Update the availability times of both the patient and station
        patient_available[patient_id] = end_time
        station_available[station] = end_time

        #Move to the next operation for the patient 
        next_operation[patient_id] += 1

    #Calculate the makespan by finding the latest operation completion time
    makespan = 0
    for operation in schedule:
        if operation["end_time"] > makespan:
            makespan = operation["end_time"]

    #Check that all operations for every patient have been scheduled 
    for patient_id in patients:
        if (next_operation[patient_id] < len (patients[patient_id])):
            raise ValueError(f"Not all operations for patient {patient_id} have been scheduled")

    return schedule, makespan

def validate_schedule(schedule,patients):
    #Check that all scheduled operations belong to a valid patient
    for operation in schedule:
        if operation["patient"] not in patients:
            return False, f"Patient {operation['patient']} is not in the list of patients"

        #Check that the start and end times for every operation are not negative
        if operation["start_time"] < 0 or operation["end_time"] < 0:
            return False, f"Operation for patient {operation['patient']} at station {operation['station']} has negative start or end time"
        
        #Check that every operation has a positive duration
        if operation["start_time"] >= operation["end_time"]:
            return False, f"Operation for patient {operation['patient']} at station {operation['station']} has invalid start and end times"

    #Check that each patient has the expected number of operations
    for patient_id in patients:
        scheduled_operations = []

        #Collect all the operations that belong to the current patient
        for operation in schedule:
            if operation["patient"] == patient_id:
                scheduled_operations.append(operation)
        
        if len(scheduled_operations) != len(patients[patient_id]):
            return False, f"Patient {patient_id} has {len(scheduled_operations)} scheduled operations, but the expected number of operations is {len(patients[patient_id])}"

        #Check that each operation uses the correct station and duration
        for i in range(len(scheduled_operations)):
            scheduled_operation = scheduled_operations[i]
            expected_operation = patients[patient_id][i]
            actual_duration = scheduled_operation["end_time"] - scheduled_operation["start_time"]
            if scheduled_operation["station"] != expected_operation["station"]:
                return False, f"Station mismatch for patient {patient_id}: The expected station is {expected_operation['station']}, but the patient was scheduled at {scheduled_operation['station']}"
            if actual_duration != expected_operation["duration"]:
                return False, f"Duration mismatch for patient {patient_id}: The expected duration is {expected_operation['duration']}, but the actual duration is {actual_duration}"

    #Check that no operations overlap with each other on the same station or for the same patient
    for i in range(len(schedule)):
        for j in range(i + 1, len(schedule)):
            operation1 = schedule[i]
            operation2 = schedule[j]

            #Check for overlapping operations assigned to the same station
            if operation1["station"] == operation2["station"]:
                if not (operation1["end_time"] <= operation2["start_time"] or operation2["end_time"] <= operation1["start_time"]):
                    return False, f"Station {operation1['station']} has overlapping operations for patients {operation1['patient']} and {operation2['patient']}"

            #Check that the same patient is not assigned two operations at the same time
            if operation1["patient"] == operation2["patient"]:
                if not (operation1["end_time"] <= operation2["start_time"] or operation2["end_time"] <= operation1["start_time"]):
                    return False, f"Patient {operation1['patient']} has overlapping operations at stations {operation1['station']} and {operation2['station']}"

    #Return true if all validations pass
    return True, "Schedule is valid"


def calculate_lowerbound(patients):
    #Store the total service times required by each patient and station
    patient_service_times = {}
    station_service_times = {}

    #Calculate the total service time for each patient
    for patient_id in patients:
        total_service_time = 0

        for operation in patients[patient_id]:
            #Add the operation duration to the patient's total service time
            total_service_time += operation["duration"]

            #Add the operation duration to the station's total service time
            station = operation["station"]
            if station not in station_service_times:
                station_service_times[station] = 0

            station_service_times[station] += operation["duration"]
        patient_service_times[patient_id] = total_service_time

    #Find the maximum total service time among all patients
    max_patient_time = max(patient_service_times.values())

    #Find the maximum total service time among all stations
    max_station_time = max(station_service_times.values())

    #The lower bound is found by taking the maximum between the values
    lower_bound = max(max_patient_time, max_station_time)

    return lower_bound  


def calculate_gap(makespan, lower_bound):
    #Calculate the difference between the makespan and the lower bound
    gap = makespan - lower_bound

    #Calculate the gap as a percentage of the lower bound
    gap_percentage = (gap / lower_bound) * 100

    return gap, gap_percentage



    
