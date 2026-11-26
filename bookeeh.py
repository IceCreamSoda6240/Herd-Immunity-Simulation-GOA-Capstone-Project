# # DRAWS ALL CHARTS

import numpy as np
from bokeh.plotting import figure, show
from bokeh.layouts import gridplot, column
from bokeh.io import output_file

R0 = {"original_covid": 2.79, "omicron": 8.2}
EFFECTIVENESS = {"original_covid": [100, 86], "omicron": [100, 44]}
VAX_RATES = list(range(0, 100, 5))
NAMES = {"original_covid": "Original COVID-19", "omicron": "Omicron"}

HISTOGRAM_RATES = {"original_covid": [0, 25, 50, 75], "omicron": [0, 70, 80, 95]}
CURVE_RATES = {"original_covid": [0, 50, 65], "omicron": [0, 80, 90]}

COLORS = {"original_covid": "#257de0", "omicron": "#f47230"}
CURVE_COLORS = {"healthy": "#00b894", "infected": "#ec4647", "recovered": "#6a4ce2", "vaccinated": "#f2a600"}
GRAY = "#8c8c8c"

def read_data(filename):
    try:
        with open(filename, "r") as file:
            return [float(line.strip()) for line in file if line.strip()]
    except FileNotFoundError:
        print(f"Error: Could not find {filename}.")
        return []


def read_curve(filename):
    frames = []
    healthy = []
    infected = []
    recovered = []
    vaccinated = []
    with open(filename, "r") as file:
        for line in file:
            parts = line.strip().split(",")
            frames.append(int(parts[0]))
            healthy.append(int(parts[1]))
            infected.append(int(parts[2]))
            recovered.append(int(parts[3]))
            vaccinated.append(int(parts[4]))
    return frames, healthy, infected, recovered, vaccinated


def file_name(disease, vax, effectiveness):
    return f"{disease}_vax{vax}_eff{effectiveness}.txt"


def label(disease, effectiveness):
    return f"{NAMES[disease]}, {effectiveness}% vaccine"


def dash(effectiveness):
    if effectiveness == 100:
        return "solid"
    return "dashed"


def theory_threshold(disease, effectiveness): # ratio herd immunity threshold (1 - 1/R0), divided by how well the vaccine works
    return (1 - 1 / R0[disease]) / (effectiveness / 100) * 100


results = {}

for disease in R0:
    for effectiveness in EFFECTIVENESS[disease]:
        avg_infected = []
        avg_patient_zero = []

        for vax in VAX_RATES:
            name = file_name(disease, vax, effectiveness)
            infected = read_data("infected/" + name)
            patient_zero = read_data("patient_zero/" + name)

            if len(infected) == 0 or len(patient_zero) == 0:
                avg_infected.append(float("nan"))
                avg_patient_zero.append(float("nan"))
                continue

            avg_infected.append(np.mean(infected) * 100)
            avg_patient_zero.append(np.mean(patient_zero))

            print(f"{label(disease, effectiveness)}, {vax}% vaccinated ({len(infected)} trials): "
                  f"average infected {avg_infected[-1]:.1f}%, "
                  f"patient zero infected {avg_patient_zero[-1]:.2f} on average")

        results[(disease, effectiveness)] = {"infected": avg_infected,
                                             "patient_zero": avg_patient_zero}


def find_threshold(avg_patient_zero): #herd immunity threshold: the lowest vaccination rate where Re drops below 1, so each infected cell infects less than one other cell on average
    for i in range(len(VAX_RATES)):
        if avg_patient_zero[i] < 1:
            return VAX_RATES[i]
    return None


thresholds = {}
print()
print("Vaccination rate needed to stop an outbreak (where Re drops below 1)")
for key in results:
    disease, effectiveness = key
    simulation = find_threshold(results[key]["patient_zero"])
    thresholds[key] = simulation
    theory = theory_threshold(disease, effectiveness)

    if simulation == None:
        simulation_text = "Re never below 1 (even at 95%)"
    else:
        simulation_text = f"{simulation}%"
    if theory > 100:
        theory_text = f"{theory:.1f}% (impossible)"
    else:
        theory_text = f"{theory:.1f}%"

    print(f"  {label(disease, effectiveness)}: simulation {simulation_text}, theory {theory_text}")
print()


def add_theory_lines(f, top): # vertical lines where the formula says outbreaks should stop on 1st graph
    for key in results:
        disease, effectiveness = key
        theory = theory_threshold(disease, effectiveness)
        if theory <= 100:
            f.line([theory, theory], [0, top], color=COLORS[disease], line_dash=dash(effectiveness),
                   line_width=1, alpha=0.6, legend_label=f"Theory: {label(disease, effectiveness)} ({theory:.0f}%)")



main = figure(title="Average outbreak size at each vaccination rate",
              x_axis_label="Cells vaccinated (%)",
              y_axis_label="Unvaccinated cells infected (%)",
              width=950, height=420,
              tooltips=[("vaccinated", "@x%"), ("infected", "@y{0.0}%")])
for key in results:
    disease, effectiveness = key
    infected = results[key]["infected"]
    main.line(VAX_RATES, infected, color=COLORS[disease], line_dash=dash(effectiveness),
              line_width=2, legend_label=label(disease, effectiveness))
    main.scatter(VAX_RATES, infected, color=COLORS[disease], size=8,
                 legend_label=label(disease, effectiveness))
add_theory_lines(main, 100)
main.add_layout(main.legend[0], "right")

# Re Graphs

re_plots = []
for disease in R0:
    f = figure(title=f"{NAMES[disease]}: cells infected by patient zero (Re)",
               x_axis_label="Cells vaccinated (%)",
               y_axis_label="Average cells infected by patient zero",
               width=475, height=400,
               tooltips=[("vaccinated", "@x%"), ("Re", "@y{0.00}")])
    for effectiveness in EFFECTIVENESS[disease]:
        measured = results[(disease, effectiveness)]["patient_zero"]
        f.line(VAX_RATES, measured, color=COLORS[disease], line_dash=dash(effectiveness),
               line_width=2, legend_label=f"Measured, {effectiveness}% vaccine")
        f.scatter(VAX_RATES, measured, color=COLORS[disease], size=8,
                  legend_label=f"Measured, {effectiveness}% vaccine")

        theory = []
        for vax in VAX_RATES:
            theory.append(R0[disease] * (1 - vax / 100 * effectiveness / 100))
        f.line(VAX_RATES, theory, color=GRAY, line_dash=dash(effectiveness), line_width=1.5,
               legend_label=f"Theory, {effectiveness}% vaccine")

    f.line([0, 95], [1, 1], color=GRAY, line_dash="dotted", line_width=2,
           legend_label="Re = 1 (outbreaks shrink below this line)")
    f.add_layout(f.legend[0], "below")
    re_plots.append(f)

re_grid = gridplot([re_plots])


# Histograms of Outbreak Size

def create_histogram(data, title, color):
    hist = np.histogram(data, bins=10, range=(0, 100))
    yVals = hist[0]
    xVals = hist[1]

    xBarWidth = xVals[1] - xVals[0]
    xVals = xVals + xBarWidth / 2
    xVals = xVals[0:-1]

    f = figure(title=title,
               x_axis_label="Unvaccinated cells infected (%)",
               y_axis_label="Number of trials",
               width=300, height=280)
    f.vbar(x=xVals, width=xBarWidth, top=yVals, line_color="white", fill_color=color)
    return f


hist_rows = []
for disease in R0:
    row = []
    for vax in HISTOGRAM_RATES[disease]:
        data = read_data("infected/" + file_name(disease, vax, 100))
        percents = []
        for share in data:
            percents.append(share * 100)
        row.append(create_histogram(percents, f"{NAMES[disease]}, {vax}% vaccinated", COLORS[disease]))
    hist_rows.append(row)

hist_grid = gridplot(hist_rows)


# Outbreak curves

def create_curve_plot(filename, title, show_legend):
    frames, healthy, infected, recovered, vaccinated = read_curve(filename)

    f = figure(title=title, x_axis_label="Time (frames, 400 = one infectious period)",
               y_axis_label="Number of cells",
               width=330, height=320)
    f.line(frames, healthy, color=CURVE_COLORS["healthy"], line_width=2, legend_label="Healthy")
    f.line(frames, infected, color=CURVE_COLORS["infected"], line_width=2, legend_label="Infected")
    f.line(frames, recovered, color=CURVE_COLORS["recovered"], line_width=2, legend_label="Recovered")
    f.line(frames, vaccinated, color=CURVE_COLORS["vaccinated"], line_width=2, legend_label="Vaccinated (protected)")
    f.legend.location = "center_right"
    f.legend.visible = show_legend
    return f


curve_plots = []
for disease in R0:
    row = []
    for vax in CURVE_RATES[disease]:
        show_legend = (vax == CURVE_RATES[disease][-1])
        row.append(create_curve_plot("curves/" + file_name(disease, vax, 100),
                                     f"{NAMES[disease]}, {vax}% vaccinated (one trial)", show_legend))
    curve_plots.append(row)

for row in curve_plots:
    for f in row:
        f.x_range = curve_plots[0][0].x_range
        f.y_range = curve_plots[0][0].y_range

curve_grid = gridplot(curve_plots)


output_file("herd_immunity_charts.html", title="Herd immunity charts")
show(column(main, re_grid, hist_grid, curve_grid))