import matplotlib.pyplot as plt

def plot_gantt_chart(schedule):
    #Get all unique stations from the schedule
    stations = []
    for operation in schedule:
       station = operation["station"]
       if station not in stations:
           stations.append(station)

    #Create the figure and axis for the Gantt chart
    fig,ax = plt.subplots()
    station_positions = {}

    #Each station is assigned a position on the y-axis for plotting
    for station_index, station in enumerate(stations):
        station_positions[station] = station_index

    #Get all the unique patient IDs from the schedule to assign colors
    patient_ids = []
    for operation in schedule:
        patient_id = operation["patient"]
        if patient_id not in patient_ids:
            patient_ids.append(patient_id)

    #Each patient is assigned a unique color for the Gantt chart
    patient_colors = {}
    for index, patient_id in enumerate(patient_ids):
        patient_colors[patient_id] = plt.cm.tab20(index % 20)

    #Plot each operation as a horizontal bar in the Gantt chart
    for operation in schedule:
        patient_id = operation["patient"]
        station = operation["station"]
        start_time = operation["start_time"]
        end_time = operation["end_time"]

        #Calculate the position and width of the bar for the operation
        bar_position = station_positions[station]
        bar_width = end_time - start_time 

        #Plot the horizontal bar for the operation with its assigned color and label
        ax.barh(bar_position, bar_width, left=start_time, height=0.5, color=patient_colors[patient_id],edgecolor='black')

        #Calculate the middle position of the bar to place the patient ID label
        middle = start_time + bar_width / 2
        ax.text(middle, bar_position, patient_id)

    #Set the y-ticks and labels for the Gantt chart, along with axis labels and title
    ax.set_yticks(range(len(stations)))
    ax.set_yticklabels(stations)
    ax.set_xlabel('Time')
    ax.set_ylabel('Stations')
    ax.set_title('Gantt Chart of Patient Scheduling')
    ax.grid(axis='x')

    #Adjust the layout of the Gantt chart to prevent labels from being cut off and ensure proper spacing
    plt.tight_layout()

    #Show the Gantt chart
    plt.show()

def plot_convergence_chart(best_makespans, average_makespans):
    #Create the figure and axis for the convergence plot
    fig,ax = plt.subplots()

    #Assign a generation number to each makespan value for plotting
    generations = range(len(best_makespans))

    #Plot the best and average makespan values over generations with different line styles and colors
    ax.plot(generations, best_makespans, marker='o', linestyle='-', color='blue', label='Best Makespan')
    ax.plot(generations, average_makespans, marker='o', linestyle='--', color='purple', label='Average Makespan')

    #Set the x and y labels, title, and legend for the convergence plot
    ax.set_xlabel('Generation')
    ax.set_ylabel('Makespan')
    ax.set_title('Convergence Plot of Genetic Algorithm')
    ax.legend()

    #Add grid lines to the convergence plot along both x and y axes
    ax.grid(axis='x')
    ax.grid(axis='y')

    #Adjust the layout of the convergence plot to prevent labels from being cut off and ensure proper spacing
    plt.tight_layout()
    plt.show()
