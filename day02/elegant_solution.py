# source: https://www.reddit.com/r/adventofcode/s/FvPPd4MRgH

from pathlib import Path

INPUT_PATH = Path(__file__).with_name("input.txt")


letters_map = "roygbv"

task_data = INPUT_PATH.read_text()




print("Part 2:", len(task_data)*6-5  )

