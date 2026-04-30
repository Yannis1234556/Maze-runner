#Importing the Optional function, allowing functions' arguments to be \ 
# optional when specified
from typing import Optional

#Initialising a global list
runner_steps = [] 

#Import the funcitons built in the maze.py
from maze import (  
    create_maze,
    get_dimensions,
    get_walls,
    add_horizontal_wall,
    add_vertical_wall,
)

#Create a new runner with the given starting position (x,y) and \
# starting orientation (N/E/S/W)
#The arguments are optional to provide
#If no argument given, set the default starting position at (0,0) and \
# orientation = "N"
def create_runner(
    x_position:int = 0, 
    y_position:int = 0, 
    orientation:str = "N"
) -> dict:
    new_runner = {"x":x_position, "y":y_position, "orientation":orientation}   
    return new_runner

#Return the runner current x position
def get_x(runner:dict)-> int:
    return runner["x"]

#Return the runner current y position
def get_y(runner:dict)-> int:
    return runner["y"]

#Return the runner current orientation
def get_orientation(runner:dict)-> str:
    return runner["orientation"] 

#Turn the runner left or right (Changing the runner's orientation)
def turn(runner:dict, direction:str)-> dict:
    #Make sure that the given direction is valid
    while direction != "Left" and direction != "Right":
        direction = str(
            input("Direction input invaild. PLease enter a vaild direction: ")
    )
    #Changing the runner's orientation base on the given direction and \
    # their current orientation
    if direction == "Left":
        if runner["orientation"] == "N":
            runner["orientation"] = "W"
        elif runner["orientation"] == "E":
            runner["orientation"] = "N"
        elif runner["orientation"] == "S":
            runner["orientation"] = "E"
        elif runner["orientation"] == "W":
            runner["orientation"] = "S"
    elif direction == "Right":
        if runner["orientation"] == "N":
            runner["orientation"] = "E"
        elif runner["orientation"] == "E":
            runner["orientation"] = "S"
        elif runner["orientation"] == "S":
            runner["orientation"] = "W"
        elif runner["orientation"] == "W":
            runner["orientation"] = "N"
    return runner

#Move the runner one step forwad, by changing it's position \
# (x or y depending on their orientation)
def forward(runner:dict)-> dict:
    #Using the global list - runner_steps in this function
    global runner_steps

    if runner["orientation"] == "N":
        runner["y"] = runner["y"] + 1
    elif runner["orientation"] == "S":
        runner["y"] = runner["y"] - 1
    elif runner["orientation"] == "E":
        runner["x"] = runner["x"] + 1
    elif runner["orientation"] == "W":
        runner["x"] = runner["x"] - 1

    #Storing all steps (x, y, orientation) that the runner took to move from \
    # the starting position to the goal in the runner_steps list
    runner_steps.append(runner.copy())
    return runner

#Returning whether there exist a wall on the left, front and right side of \
# the runner (base on thier current position and orientation)
def sense_walls(runner:dict, maze:dict)-> tuple[bool, bool, bool]:
    north_wall, east_wall, south_wall, west_wall = get_walls(
        maze, 
        runner["x"], 
        runner["y"]
    )
    if runner["orientation"] == "N":
        return west_wall, north_wall, east_wall
    elif runner["orientation"] == "E":
        return north_wall, east_wall, south_wall
    elif runner["orientation"] == "S":
        return east_wall, south_wall, west_wall
    elif runner["orientation"] == "W":
        return south_wall, west_wall, north_wall

#Deciding whether to allow the runner from going forward
def go_straight(runner:dict, maze:dict)-> dict:
    left_wall, front_wall, right_wall = sense_walls(runner, maze)

    #Check if there exists a wall infront of the runner
    #If a front wall exist, raise a ValueError, else move the runner forward
    if front_wall:
        raise ValueError()
    return forward(runner)

#Left-hug-Algorithm, checking all the existing wall from the runner's current \
# position, prioritising the runner to move left, forward, right and then \
# back relatively 
#Returning the runner position, orientation and it's movement
def move(runner:dict, maze:dict)-> tuple[dict, str]:
    left_wall, front_wall, right_wall = sense_walls(runner, maze)
    if not left_wall:
        runner = turn(runner, "Left")
        runner = go_straight(runner, maze)
        return runner, "LF"
    elif front_wall == False:
        runner = go_straight(runner, maze)
        return runner, "F"
    elif right_wall == False:
        runner = turn(runner, "Right")
        runner = go_straight(runner, maze)
        return runner, "RF"
    elif left_wall == True and front_wall == True and right_wall == True:
        runner = turn(runner, "Left")
        runner = turn(runner, "Left")
        runner = go_straight(runner, maze)
        return runner, "B"

#Exploring the entire maze using the left hug algorithm 
#The argument goal is optional, it is default to None
def explore(runner:dict, maze:dict, goal:Optional[tuple[int, int]] = None)-> \
    list | list[tuple[int, int, str]]:
    #Using the globale list - runner_steps in this function as the forward \
    # function will be called within
    global runner_steps

    if goal is None:
        #The goal become the top-right corner of the maze if not given
        goal = get_dimensions(maze)

    #Initialising a exploration list
    initial_to_goal = []

    #Initialising the stepping format
    step_list = [0, 0, ""]
    #Stop only when goal was reached
    while runner["x"] != goal[0] or runner["y"] != goal[1]:
        #Updating the step_list with updated information
        step_list[0] = (runner["x"])
        step_list[1] = (runner["y"])
        runner, movement = move(runner, maze)
        step_list[2] = (movement)
        #Turning the step (step_list) into a tuple format
        step_tuple = tuple(step_list)
        #Add the tuple step_list be added to the exploration list 
        initial_to_goal.append(step_tuple)

    return initial_to_goal