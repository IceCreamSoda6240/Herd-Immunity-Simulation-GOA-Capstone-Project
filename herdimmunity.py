# RUNS ALL WITHOUT DRAWING
# saves one txt file per setting in each folder
#   eg. infected/omicron_vax60_eff100.txt = Omicron, 60% vaccinated, 100% effective vaccine
# folders:   
#   infected/      one line per trial: share of unvaccinated cells that got infected
#   patient_zero/  one line per trial: how many cells patient zero infected
#   curves/        first trial only, one line per frame: frame,healthy,infected,recovered,vaccinated

import random
import math
import os

WIDTH = 800
HEIGHT = 600

GREEN = "#42f45f"
RED = "#f44141"
PURPLE = "#b07fd4"
BLUE = "#4287f5"
COLORS = {"healthy": GREEN, "infected": RED, "recovered": PURPLE, "vaccinated": BLUE}

NUM_CELLS = 200

# R0 = c x p x d
#   c = new contacts per frame - measured by letting one cell move for 400 frames
#       and counting the new cells it touched, averaged over 400 trials (0.0243).
#   d = frames a cell stays infectious (kept at 400, which is 10 days at 24 frames/day)
#   p = chance that one contact passes the infection on, worked out from the real R0

CONTACTS_PER_FRAME = 0.0243
INFECTIOUS_FRAMES = 400
R0 = {"original_covid": 2.79, "omicron": 8.2}    # Liu et al. (2020); Liu and Rocklov (2022)

TRIALS = 50
EFFECTIVENESS = {"original_covid": [100, 86], "omicron": [100, 44]}   # % (Plans-Rubio 2022)


class Vector:
    def __init__(self, h, v):
        self.h = float(h)
        self.v = float(v)

    def add(self, otherVector):
        self.h += otherVector.h
        self.v += otherVector.v

    def subtract(self, otherVector):
        self.h -= otherVector.h
        self.v -= otherVector.v

    def multiply(self, scalar):
        self.h *= scalar
        self.v *= scalar

    def divide(self, scalar):
        if scalar != 0:
            self.h /= scalar
            self.v /= scalar

    def length(self):
        return math.sqrt(self.h**2 + self.v**2)

    def normalize(self):
        current_length = self.length()
        if current_length != 0:
            self.divide(current_length)


class Point:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

    def move(self, vector):
        self.x += vector.h
        self.y += vector.v

    def distance(self, other_point):
        return math.sqrt((other_point.x - self.x)**2 + (other_point.y - self.y)**2)


class Cell:
    def __init__(self):
        self.location = Point(random.uniform(7, WIDTH - 7), random.uniform(7, HEIGHT - 7))
        self.velocity = Vector(random.uniform(-2, 2), random.uniform(-2, 2))
        if self.velocity.length() > 2:
            self.velocity.normalize()
            self.velocity.multiply(2)

        self.size = 7
        self.state = "healthy"
        self.vaccinated = False
        self.sick_frames = 0
        self.infections = 0
        self.touching = []

    def move_cell(self):
        self.location.move(self.velocity)

        if self.location.x - self.size < 0:
            self.location.x = self.size
            self.velocity.h *= -1
        elif self.location.x + self.size > WIDTH:
            self.location.x = WIDTH - self.size
            self.velocity.h *= -1

        if self.location.y - self.size < 0:
            self.location.y = self.size
            self.velocity.v *= -1
        elif self.location.y + self.size > HEIGHT:
            self.location.y = HEIGHT - self.size
            self.velocity.v *= -1

    def spread(self, cells, chance):
        # each NEW contact (a cell it wasn't touching last frame) is one chance to infect
        now_touching = []
        for othercell in cells:
            if othercell == self:
                continue
            if abs(othercell.location.x - self.location.x) > self.size * 2:
                continue
            if abs(othercell.location.y - self.location.y) > self.size * 2:
                continue
            if self.location.distance(othercell.location) < self.size * 2:
                now_touching.append(othercell)
                if othercell not in self.touching:
                    if othercell.state == "healthy" and random.random() < chance:
                        othercell.state = "infected"
                        self.infections += 1
        self.touching = now_touching


def transmission_chance(disease): # R0 = c x p x d, so p = R0 / (c x d)
    return R0[disease] / (CONTACTS_PER_FRAME * INFECTIOUS_FRAMES)


def new_trial(vax, effectiveness):
    cells = [Cell() for _ in range(NUM_CELLS)]

    cells[0].state = "infected"

    num_vax = round(vax / 100 * NUM_CELLS)
    for cell in cells[1:num_vax + 1]:
        cell.vaccinated = True
        if random.random() < effectiveness / 100:
            cell.state = "vaccinated"
    return cells


def step(cells, chance):
    infected = [cell for cell in cells if cell.state == "infected"]

    for cell in cells:
        cell.move_cell()

    # only cells infected before this frame can pass it on
    for cell in infected:
        cell.spread(cells, chance)

    for cell in infected:
        cell.sick_frames += 1
        if cell.sick_frames >= INFECTIOUS_FRAMES:
            cell.state = "recovered"


def anyone_infected(cells):
    return any(cell.state == "infected" for cell in cells)


def share_infected(cells):
    # share of the unvaccinated cells (not counting patient zero) that got infected
    unvaccinated = 0
    infected = 0
    for cell in cells[1:]:
        if not cell.vaccinated:
            unvaccinated += 1
            if cell.state == "recovered":
                infected += 1
    return infected / unvaccinated


# data collection functions to save results to files

def file_name(disease, vax, effectiveness):
    return f"{disease}_vax{vax}_eff{effectiveness}.txt"


def save_list(filename, values):
    with open(filename, "w") as file:
        for value in values:
            file.write(str(value) + "\n")


def add_line(filename, value):
    with open(filename, "a") as file:
        file.write(str(value) + "\n")


def curve_line(frame, cells):
    counts = {"healthy": 0, "infected": 0, "recovered": 0, "vaccinated": 0}
    for cell in cells:
        counts[cell.state] += 1
    return f"{frame},{counts['healthy']},{counts['infected']},{counts['recovered']},{counts['vaccinated']}"


def run_trial(disease, vax, effectiveness, save_curve):
    chance = transmission_chance(disease)
    cells = new_trial(vax, effectiveness)
    curve = []
    frame = 0
    while anyone_infected(cells):
        if save_curve:
            curve.append(curve_line(frame, cells))
        step(cells, chance)
        frame += 1
    if save_curve:
        curve.append(curve_line(frame, cells))
        save_list("curves/" + file_name(disease, vax, effectiveness), curve)
    return cells


def run_fast():
    for folder in ["infected", "patient_zero", "curves"]:
        os.makedirs(folder, exist_ok=True)

    for disease in R0:
        for effectiveness in EFFECTIVENESS[disease]:
            for vax in range(0, 100, 5):
                name = file_name(disease, vax, effectiveness)

                save_list("infected/" + name, [])
                save_list("patient_zero/" + name, [])

                for trial in range(TRIALS):
                    cells = run_trial(disease, vax, effectiveness, trial == 0)
                    share = round(share_infected(cells), 4)
                    add_line("infected/" + name, share)
                    add_line("patient_zero/" + name, cells[0].infections)
                    print(name, "trial", trial + 1, "of", TRIALS, "- share infected:", share)


if __name__ == "__main__":
    run_fast()