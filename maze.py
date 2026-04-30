#Creating a new maze (dict) with given width and height numbers
#Both width and height arguments are optional
#If no argument were given, it will set both width and height to 5 by default
#Four lists created to store each individual wall
def create_maze(width:int = 5, height:int = 5)-> dict: 
    new_maze = {
        "width" : width,
        "height" : height,
        "internal_vertical_walls" : [],
        "internal_horizontal_walls" : [],
        "external_vertical_walls" : [],
        "external_horizontal_walls" : []
    }

    #Storing the external horizontal walls of the maze base on the maze size
    for i in range(width):
        new_maze["external_horizontal_walls"].append((i, 0))
        new_maze["external_horizontal_walls"].append((i, height))
    
    #Storing the external vertical walls of the maze base on the maze size
    for j in range(height):
        new_maze["external_vertical_walls"].append((0, j))
        new_maze["external_vertical_walls"].append((width, j))

    return new_maze

#Adding a horizontal internal wall in the given maze map
def add_horizontal_wall(maze:dict, x_coordinate:int, horizontal_line:int)-> \
    dict:
    maze["internal_horizontal_walls"].append((x_coordinate, horizontal_line))
    return maze

#Adding a vertical internal wall in the given maze map
def add_vertical_wall(maze:dict, y_coordinate:int, vertical_line:int)-> \
    dict:
    maze["internal_vertical_walls"].append((vertical_line, y_coordinate))
    return maze

#Getting the size of the maze (width and height)
def get_dimensions(maze:dict)-> tuple[int, int]:
    return maze["width"], maze["height"]

#Checking whethere a wall exists at the north, east, south, west side of the \
# current position
def get_walls(maze:dict, x_coordinate:int, y_coordinate:int)->\
    tuple[bool ,bool, bool, bool]:
    #Make sure both x_coordinate and y_coordinate are int
    x_coordinate = int(x_coordinate)
    y_coordinate = int(y_coordinate)

    #Initialising boolean variables
    north_exists_wall = False
    east_exist_wall = False
    south_exist_wall = False
    west_exists_wall = False
    #Cheaking whther a wall exists in different direction while aliging the x,\
    # y coordinates and h,vline 
    if (x_coordinate, y_coordinate + 1) in (maze["internal_horizontal_walls"]):
        north_exists_wall = True
    if (x_coordinate, y_coordinate + 1) in (maze["external_horizontal_walls"]):
        north_exists_wall = True
    if (x_coordinate, y_coordinate) in (maze["internal_horizontal_walls"]):
        south_exist_wall = True
    if (x_coordinate, y_coordinate) in (maze["external_horizontal_walls"]):
        south_exist_wall = True
    if (x_coordinate + 1, y_coordinate) in (maze["internal_vertical_walls"]):
        east_exist_wall = True
    if (x_coordinate + 1, y_coordinate) in (maze["external_vertical_walls"]):
        east_exist_wall = True
    if (x_coordinate, y_coordinate) in (maze["internal_vertical_walls"]):
        west_exists_wall = True
    if (x_coordinate, y_coordinate) in (maze["external_vertical_walls"]):
        west_exists_wall = True
    return (
        north_exists_wall, east_exist_wall, 
        south_exist_wall, west_exists_wall
    )