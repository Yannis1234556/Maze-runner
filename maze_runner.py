#Importing Optional function
from typing import Optional
#Importing argparse to allow the Python script to handle command-line arguments
import argparse
from argparse import ArgumentParser
import sys
import os
#utils used for testing
import utils
#Allow deep copying 
import copy
#Importing the global list - runner steps from runner.py
from runner import runner_steps

#Import the functions built in runner.py
from runner import(
    create_runner,
    get_x,
    get_y,
    get_orientation,
    turn, 
    forward,
    sense_walls,
    go_straight,
    move,
    explore
)

#Import the funcitons built in the maze.py
from maze import (  
    create_maze,
    get_dimensions,
    get_walls,
    add_horizontal_wall,
    add_vertical_wall,
)

#Initialising new variables and list
width = 0
height = 0
_last_path_info = None

#Removing suplicates, helps with achieving the final shortest path
def remove_duplicates(path:list[tuple[int, int, str]])->\
    list[tuple[int, int, str]]:
    last_index = {}

    #Indexing each of the steps in path
    for i, (x, y, movement) in enumerate(path):
        last_index[(x, y)] = i

    #keeping the latest step for duplicated ones
    shortest_path_list = []
    for i, step in enumerate(path):
        x, y, movement = step
        if last_index[(x,y)] == i:
            shortest_path_list.append(step)
    
    return shortest_path_list

#Writing the exploration path into a csv file with csv formatting
def write_exploration_csv(exploration_path:list[tuple[int, int, str]]):
    import csv

    indexed_path = []

    #Adding index to each step in the exploration path
    for i, (x, y, movement) in enumerate(exploration_path):
        index = i + 1
        indexed_path.append((index, x, y, movement))

    #Opening and writing the csv file with given format
    with open("exploration.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Step", "x-coordinate", "y-coordinate", "Actions"])
        writer.writerows(indexed_path)

#Writing the statistic of the path found in to a txt document 
def write_statistic_txt(maze_file_name:str, exploration_path:\
    list[tuple[int, int, str]], shortest_path_info:list[tuple[int, int, str]]):
    exploration_steps = len(exploration_path)
    shortest_path_length = len(shortest_path_info)

    #Calculating score of the algorithm for that maze with given formula
    score = (exploration_steps/4) + shortest_path_length

    #Opening and writing the txt file with given format
    with open("statistics.txt", "w") as file:
        file.write(f"{maze_file_name}\n")
        file.write(f"{score}\n")
        file.write(f"{exploration_steps}\n")
        file.write(f"{shortest_path_info}\n")
        file.write(f"{shortest_path_length}")

#Finding the shortest path with left-hug algorithm
#Both starting and goal argument are Optional, they are both defaulted to None
def shortest_path(maze:dict, starting:Optional[tuple[int, int]] = None,\
    goal:Optional[tuple[int, int]] = None)-> list[tuple[int, int, str]]:
    #Using the two global list - _last_pat_info and runner_steps \
    # in this function
    global _last_path_info
    global runner_steps

    #Set the bottom-left corner of the maze as the starting point if not given
    if starting is None:
        starting = (0, 0)
    #Set the top-right corner of the maze as the goal if not given 
    if goal is None:
        w, h = get_dimensions(maze)
        goal = (w-1, h-1)
    
    #Creating a runner for that maze with the starting point
    runner = create_runner(starting[0], starting[1])

    #Get the exploration path 
    path_info = explore(runner, maze, goal)

    #Get the runner_step for the exploration path, using a deepcopy
    runner_step = copy.deepcopy(runner_steps)

    _last_path_info = path_info

    #Check whether the whole backtracked or not 
    backtrack = False
    for x, y, movement in path_info:
        if movement == "B":
            backtrack = True
            break
    
    #If it has no backtrack at all, means that the exploration path is already\
    # the shortest path that can be found, so return the exploration path
    if not backtrack:
        return path_info

    #Create a graph, using a dict format (tuple : list[tuple])
    graph = {}
    coord_to_key = {}

    steps = len(path_info)

    #Loop through runner_steps and path_info together and combine each steps \
    # with their relative orientation using the graph created
    #The next step act as the value of the current step(key)
    #If the current step alreadt exists as a key in the graph, append the \
    # next step to it's value list 
    #Else create a new key and store the next step as a tuple in its value list
    for step in range(steps):
        x, y, movement = path_info[step]
        orientation = runner_step[step]["orientation"]
        step_tuple = (x, y, movement, orientation)

        if (x, y) not in coord_to_key:
            coord_to_key[(x, y)] = step_tuple

        key_to_use = coord_to_key[(x, y)]

        if key_to_use not in graph:
            graph[key_to_use] = []

        if step + 1 < steps:
            nextx, nexty, nextmovement = path_info[step+1]
            nextorientation = runner_step[step+1]["orientation"]
            nextstep_tuple = (nextx, nexty, nextmovement, nextorientation)
            graph[key_to_use].append(nextstep_tuple)

    #Make a deepcopy of the orginal graph
    graph_copy = copy.deepcopy(graph)

    reach_goal = []
    first_key = next(iter(graph))
    last_key = path_info[-1]
    current_element = first_key

    #Creating a path from the graph by starting with the starting point and \
    # take the last element of it's value list
    while current_element[:2] != last_key[:2]:
        reach_goal.append((current_element[:3]))
        next_steps = graph.get(current_element, [])
        length = len(next_steps)

        #If the value list length is 1, meaning that no backtracking has been \
        # done yet, can handle it normally with it current orientation
        if length == 1:
            current_element = next_steps[0]
            add_element = current_element[:3]

        #If the value list length is bigger than 1, then backtracking has \
        # been done and need to handle with it's orientation 
        else:
            current_orientation = current_element[3]
            previous_orientation = current_orientation

            #Finding the appropriate orientation
            for key, value_list in graph.items():
                if current_element in value_list:
                    previous_element = key
                    previous_orientation = previous_element[3]
                    break
            #Replacing the old orientation with the updated orientation
            for key in list(graph.keys()):
                if key == current_element:
                    new_key = (key[0], key[1], key[2], previous_orientation)
                    value_list = graph[key]
                    graph.pop(key)
                    graph[new_key] = value_list
                    current_element = new_key
                    break

            next_element = next_steps[-1]
            last_element = current_element
            #Updating the correct movement with the updated orientation
            if previous_orientation == "N":
                if last_element[0] - 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "LF"
                elif last_element[0] == next_element[0] and \
                    last_element[1] + 1 == next_element[1]:
                    movement = "F"
                elif last_element[0] + 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "RF"
                elif last_element[0] == next_element[0] and \
                    last_element[1] - 1 == next_element[1]:
                    movement = "B"
            elif previous_orientation == "E":
                if last_element[0] == next_element[0] and \
                    last_element[1] + 1 == next_element[1]:
                    movement = "LF"
                elif last_element[0] + 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "F"
                elif last_element[0] == next_element[0] and \
                    last_element[1] - 1 == next_element[1]:
                    movement = "RF"
                elif last_element[0] - 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "B"
            elif previous_orientation == "S":
                if last_element[0] + 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "LF"
                elif last_element[0] == next_element[0] and \
                    last_element[1] - 1 == next_element[1]:
                    movement = "F"
                elif last_element[0] - 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "RF"
                elif last_element[0] == next_element[0] and \
                    last_element[1] + 1 == next_element[1]:
                    movement = "B"
            elif previous_orientation == "W":
                if last_element[0] == next_element[0] and \
                    last_element[1] - 1 == next_element[1]:
                    movement = "LF"
                elif last_element[0] - 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "F"
                elif last_element[0] == next_element[0] and \
                    last_element[1] + 1 == next_element[1]:
                    movement = "RF"
                elif last_element[0] + 1 == next_element[0] and \
                    last_element[1] == next_element[1]:
                    movement = "B"
            add_element = (last_element[0], last_element[1], movement)
            current_element = next_steps[-1]
            #Adding the updated step (x, y, movement) to the reach goal list
            reach_goal.append(add_element)

    second_last_value_list = []

    #Using the copied original graph to take the correct orientation for \
    # the final step of the maze 
    for key, value_list in graph_copy.items():
        if not value_list:
            second_last_value_list.append(key)
            continue
        value = value_list[-1]
        length_of_list = len(value_list)
        if (value[:2] == last_key[:2]) and length_of_list <= 1:
            second_last_value_list.append(key)
    
    second_last_value = second_last_value_list[0]

    #Update the step (x, y, movement) base on the correct orientation
    if second_last_value[3] == "N":
        if last_key[0] - 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'LF')
        elif last_key[0] == goal[0] and last_key[1] + 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'F')
        elif last_key[0] + 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'RF')
        elif last_key[0] == goal[0] and last_key[1] - 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'B')
    elif second_last_value[3] == "E":
        if last_key[0] == goal[0] and last_key[1] + 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'LF')
        elif last_key[0] + 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'F')
        elif last_key[0] == goal[0] and last_key[1] - 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'RF')
        elif last_key[0] - 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'B')
    elif second_last_value[3] == "S":
        if last_key[0] + 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'LF')
        elif last_key[0] == goal[0] and last_key[1] - 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'F')
        elif last_key[0] - 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'RF')
        elif last_key[0] == goal[0] and last_key[1] + 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'B')
    elif second_last_value[3] == "W":
        if last_key[0] == goal[0] and last_key[1] - 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'LF')
        elif last_key[0] - 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'F')
        elif last_key[0] == goal[0] and last_key[1] + 1 == goal[1]:
            final_element = (last_key[0], last_key[1], 'RF')
        elif last_key[0] + 1 == goal[0] and last_key[1] == goal[1]:
            final_element = (last_key[0], last_key[1], 'B')

    #Appending the final step to the reach goal list 
    reach_goal.append(final_element)

    #Removing duplicates with the remove_duplicates function
    reach_goal = remove_duplicates(reach_goal)

    #Writing a csv file on the exploration path of the maze
    write_exploration_csv(path_info)

    return reach_goal

#Reading maze file to see if it is an appropriate maze
#If it is an appropriate maze, create the maze 
#Else, raise a suitable error 
def maze_reader(maze_file:str)-> tuple[int, int, dict, list]:
    #Using global variable width and height to help creating the maze 
    global width
    global height
    previousline_width = 0
    error = False

    #Raise error if file not found in the current working directory 
    if not os.path.exists(maze_file):
        raise FileNotFoundError(
            ("Maze File " + maze_file +
             " cannot be found in the current working directory")
        )

    with open(maze_file, "r") as file:
        #Raise file if the file is not readable 
        if not file.readable():
            raise IOError(f"Maze file {maze_file} is not readable")

        #Checking with the lengths and format (e.g. characters) of the \
        # maze file
        first_line = file.readline().strip()
        for n in first_line:
            previousline_width += 1

        lines = file.readlines()
        for i in lines:
            height += 1
        height += 1
        if height < 2 or (height % 2 == 0):
            error = True

        for i in lines:
            width = (len(i))
            if "\n" in i:
                 width -= 1
            for j in i:
                if j != "#" and j != "." and j != "\n":
                    error = True 
            if width < 2 or (width % 2 == 0) or width != previousline_width: 
                width = 0
                #Raise error if the lengths of the maze varies
                raise ValueError(
                    ("Maze file " + maze_file +
                     " is invaild, lines of maze have different lengths")
                )
        
        #Checking the character/symbol (#) of both the horizontal and vertical\
        # external walls
        for symbol in first_line:
            if symbol != "#" and symbol != "\n":
                error = True 
        for symbol in lines[-1]:
            if symbol != "#" and symbol != "\n":
                error = True 

        if first_line[0] != "#" or first_line[-1] != "#":
            error = True 
        if lines[-1][0] != "#" or lines[-1][-1] != "#":
            error = True 
        for k in range(height-1):
            line = lines[k].rstrip("\n")
            if lines[k][0]!="#" or lines[k][-2]!="#":
                error = True 
        
        #Raise error if the format/character/symbol of the maze file is invalid
        if error:
            raise ValueError(f"Maze file {maze_file} is invaild")

        temp_width = width
        temp_height = height

        #Calculate the width and height of the maze
        maze_width = int(((temp_width - 1)/2))
        maze_height = int(((temp_height - 1)/2))

        #Create the maze
        maze = create_maze(maze_width, maze_height)

        with open(maze_file, "r") as file:
            lines = file.readlines()

            y_coor = maze_height - 1
            
            #Adding appropriate internal vertical and horizontal walls inside \
            # the created maze
            for i in range(1, len(lines)-1):
                x_coor = 0
                line = lines[i].rstrip("\n")
                for j in range(1, len(line)-1):
                    if line[j] == "#" and (i % 2 != 0) and (j % 2 == 0):
                        add_vertical_wall(maze, y_coor, x_coor + 1)
                    if line[j] == "#" and (i % 2 == 0) and (j % 2 != 0):
                        add_horizontal_wall(maze, x_coor, y_coor)
                    if j % 2 == 0:
                        x_coor += 1
                if i % 2 == 0:
                    y_coor -= 1

        #Returning the created maze dict
        return maze

#Function use to check the user input starting and goal position
#Both starting_pos and ending_pos arguments are Optional, they \
# are both defaulted to None
def pos_check(maze_file:str, starting_pos: Optional[str] = None, \
    ending_pos: Optional[str] = None):
    #Using global variables width and height for coordinates range checking
    global width
    global height

    max_width = 0
    max_height = 0

    #Calculateing the width and height (coordinates) of the maze
    max_width = ((width - 1)/2) - 1
    max_height = ((height - 1)/2) - 1

    start_coor = None
    end_coor = None

    #Checking validity of starting position if given
    if starting_pos != None:
        try:
            if not isinstance(starting_pos, str):
                #Raise error if the starting positive is not a string
                raise ValueError(
                    ('Invalid starting position format: ' + starting_pos +
                     ' must be a string')
                )
            if ", " not in starting_pos or starting_pos.count(",") != 1:
                #Raise error if the starting position format is invalid
                raise ValueError(
                    ('Invalid starting position format: ' + starting_pos + 
                     ', Expected format "x, y"')
                )
            if len(starting_pos) != 4:
                #Raise error if the starting position format is invalid
                raise ValueError(
                    ('Invalid starting position format: ' + starting_pos +
                     ', Expected format "x, y"')
                )
  
            xy_part = starting_pos.split(",")
            start_x = int(xy_part[0].strip())
            start_y = int(xy_part[1].strip())
        except:
            #Raise error if the starting position format is invalid
            raise ValueError(
                ('Invalid starting position format: ' + starting_pos +
                 ', Expected format "x, y"')
            )

        if start_x < 0 or start_x > max_width or start_y < 0 or \
            start_y > max_height:
            #Raise error if the given starting position is out of range of the\
            # maze size
            raise ValueError(
                "The input for the starting position is invalid for the maze"
            )
        
        start_coor = (start_x, start_y)

    #Checking validity of ending position if given    
    if ending_pos != None:
        try:
            if not isinstance(ending_pos, str):
                #Raise error if the ending positive is not a string
                raise ValueError(
                    ('Invalid goal position format: ' + ending_pos +
                     ' must be a string')
                )
            if ", " not in ending_pos or ending_pos.count(",") != 1:
                #Raise error if the ending position format is invalid
                raise ValueError(
                    ('Invalid goal position format: ' + ending_pos +
                     ', Expected format "x, y"')
                )
            if len(ending_pos) != 4:
                #Raise error if the ending position format is invalid
                raise ValueError(
                    ('Invalid goal position format: ' + ending_pos + 
                     ', Expected format "x, y"')
                )

            xy_part = ending_pos.split(",")
            end_x = int(xy_part[0].strip())
            end_y = int(xy_part[1].strip())
        except:
            #Raise error if the ending position format is invalid
            raise ValueError(
                ('Invalid goal position format: ' + ending_pos + 
                 ', Expected format "x, y"')
            )
        
        if end_x < 0 or end_x > max_width or end_y < 0 or end_y > max_height:
            #Raise error if the given ending position is out of range of the\
            # maze size
            raise ValueError(
                "The input for the goal position is invalid for the maze"
            )
        
        end_coor = (end_x, end_y)

    #returning starting and ending position if they are valid       
    return start_coor, end_coor

#The main function, this function will be run first when this python file \
# is ran
if __name__ == "__main__":
    #Using the argparse to write the help commands when -h is inputed as a \
    # command line
    parser = argparse.ArgumentParser(description="ECS Maze Runner")

    parser.add_argument(
        "maze", 
        help="The name of the maze file, e.g., maze1.mz"
    )

    parser.add_argument(
        "--starting", 
        help='The starting position, e.g., "2, 1"', 
        metavar="STARTING"
    )
    parser.add_argument(
        "--goal", 
        help='The goal position, e.g., "4, 5"', 
        metavar="GOAL"
    )

    #Allow to take input with command lines to interact with this python file
    args = parser.parse_args()

    #Try reading the given maze file to see if any error was raised 
    try:
        maze_read = maze_reader(args.maze)
    except (IOError, ValueError, FileNotFoundError) as e:
        print(f"Error while reading the maze file: {e}")
        #Quit the program if an error was found 
        sys.exit(1)
    
    #Testing whether the inputed starting and goal position is valid or not
    try:
        starting_pos, ending_pos = pos_check(
            args.maze, 
            args.starting, 
            args.goal
        )
    except ValueError as e:
        print(f"Error while reading the maze file: {e}")
        #Quit the program if an error was found 
        sys.exit(1)

    #If no error is found, run the shortest path function on the maze given
    reach_goal = shortest_path(maze_read, starting_pos, ending_pos)

    #Write the statistic txt document with the known information
    write_statistic_txt(args.maze, _last_path_info, reach_goal)
