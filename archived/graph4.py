from bokeh.plotting import figure, show
from bokeh.layouts import gridplot
from bokeh.io import output_file

NAMES = {"original_covid": "Original COVID-19", "omicron": "Omicron"}
CURVE_RATES = {"original_covid": [0, 50], "omicron": [0, 80]}
CURVE_COLORS = {"healthy": "#00b894", "infected": "#ec4647",
                "recovered": "#6a4ce2", "vaccinated": "#f2a600"}


def read_curve(filename):
    frames = []
    healthy = []
    infected = []
    recovered = []
    vaccinated = []
    file = open(filename, "r")
    for line in file:
        parts = line.strip().split(",")
        frames.append(int(parts[0]))
        healthy.append(int(parts[1]))
        infected.append(int(parts[2]))
        recovered.append(int(parts[3]))
        vaccinated.append(int(parts[4]))
    file.close()
    return frames, healthy, infected, recovered, vaccinated


def create_curve_plot(filename, title, show_legend):
    frames, healthy, infected, recovered, vaccinated = read_curve(filename)

    print(title + ": " + str(len(frames)) + " frames, peak infected = " + str(max(infected)) + " at frame " + str(frames[infected.index(max(infected))]))

    f = figure(
        title=title,
        x_axis_label="Frame",
        y_axis_label="Number of Cells",
        width=500,
        height=400
    )

    f.line(frames, healthy, color=CURVE_COLORS["healthy"], line_width=2, legend_label="Healthy")
    f.line(frames, infected, color=CURVE_COLORS["infected"], line_width=2, legend_label="Infected")
    f.line(frames, recovered, color=CURVE_COLORS["recovered"], line_width=2, legend_label="Recovered")
    f.line(frames, vaccinated, color=CURVE_COLORS["vaccinated"], line_width=2, legend_label="Vaccinated")
    f.legend.location = "center_right"
    f.legend.visible = show_legend
    return f


curve_plots = []
for disease in NAMES:
    row = []
    for vax in CURVE_RATES[disease]:
        if vax == CURVE_RATES[disease][-1]:
            show_legend = True
        else:
            show_legend = False
        filename = "curves/" + disease + "_vax" + str(vax) + "_eff100.txt"
        row.append(create_curve_plot(filename,
                                     NAMES[disease] + ", " + str(vax) + "% Vaccinated",
                                     show_legend))
    curve_plots.append(row)

for row in curve_plots:
    for f in row:
        f.x_range = curve_plots[0][0].x_range
        f.y_range = curve_plots[0][0].y_range

curve_grid = gridplot(curve_plots)

output_file("curves.html", title="Outbreak curves")
show(curve_grid)