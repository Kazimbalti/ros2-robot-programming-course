"""Draw a maze with text, get a Gazebo world.   python3 make_maze.py > maze.sdf
'#' is a wall, '.' is free floor, 'S' is where the robot starts (world origin).
"""
import pathlib

MAZE = """
###########
#S..#.....#
###.#.###.#
#...#.#...#
#.###.#.###
#.....#...#
#.#####.#.#
#.......#.#
###########
"""
CELL, HEIGHT = 0.5, 0.4        # metres

rows = MAZE.split()
sr, sc = next((r, row.index('S')) for r, row in enumerate(rows) if 'S' in row)
walls = []
for r, row in enumerate(rows):
    for c, ch in enumerate(row):
        if ch == '#':
            x, y = (c - sc) * CELL, (sr - r) * CELL
            box = f'<geometry><box><size>{CELL} {CELL} {HEIGHT}</size></box></geometry>'
            walls.append(
                f'      <collision name="c{r}_{c}"><pose>{x} {y} {HEIGHT/2} 0 0 0</pose>{box}</collision>\n'
                f'      <visual name="v{r}_{c}"><pose>{x} {y} {HEIGHT/2} 0 0 0</pose>{box}'
                '<material><ambient>0.2 0.4 0.7 1</ambient><diffuse>0.2 0.4 0.7 1</diffuse></material></visual>\n')

model = ('    <model name="maze"><static>true</static><link name="link">\n'
         + ''.join(walls) + '    </link></model>\n')
empty = (pathlib.Path(__file__).resolve().parent / 'empty.sdf').read_text()
print(empty.replace('name="empty"', 'name="maze"').replace('  </world>', model + '  </world>'), end='')
