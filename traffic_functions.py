def next_light(color):
    if color == "red":
        return "green"
    elif color == "green":
        return "yellow"
    
    return "red"           


def wait_time(color):
    if color == "red":
        return 5
    elif color == "green":
        return 4
    
    return 2        


def car_speed(color, speed):
    if color == "green":
        speed == 8
        return speed

    elif color == "yellow":
        half_of_speed = speed / 2 
        return half_of_speed

    elif color == "red":    
        return speed == 0 


def can_cross(color):
    if color == "red":
        return True

    return False    

# next_light(color): the light gets its current color. Tell it which color comes next. After red comes green, after green comes yellow, and after yellow comes red again.

# wait_time(color): tell the light how many seconds to stay on that color. Red stays 5 seconds, green 4 seconds and yellow 2 seconds.

# car_speed(color, speed): the car sees the light and asks how fast it should go. On green it goes at full speed, which is 8. On yellow it slows down to half of its current speed. On red it stops, so the speed is 0.

# can_cross(color): the person on the sidewalk asks if they can cross. Say yes (True) only when the light is red, because that's when the cars stop. Otherwise say no (False).