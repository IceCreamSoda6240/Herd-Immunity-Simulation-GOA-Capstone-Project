from bokeh.plotting import figure, show
from bokeh.layouts import gridplot
from bokeh.io import output_file


def read_curve(filename):
    frames = []
    healthy = []
    infected = []
    recovered = []
    file = open(filename, "r")
    for line in file:
        parts = line.strip().split(",")
        frames.append(int(parts[0]))
        healthy.append(int(parts[1]))
        infected.append(int(parts[2]))
        recovered.append(int(parts[3]))
    file.close()
    return frames, healthy, infected, recovered


def create_curve_plot(filename, title):
    frames, healthy, infected, recovered = read_curve(filename)

    f = figure(
        title=title,
        x_axis_label="Frame",
        y_axis_label="Number of Cells",
        width=500,
        height=400
    )

    f.line(frames, healthy, color="#42f45f", line_width=2, legend_label="Healthy")
    f.line(frames, infected, color="#f44141", line_width=2, legend_label="Infected")
    f.line(frames, recovered, color="#b07fd4", line_width=2, legend_label="Recovered")
    f.legend.location = "center_right"

    return f


plot1 = create_curve_plot("curves/original_covid_vax0_eff100.txt", "Original COVID-19, 0% Vaccinated")
plot2 = create_curve_plot("curves/omicron_vax0_eff100.txt", "Omicron, 0% Vaccinated")
plot2.x_range = plot1.x_range    # same frame scale on both, so the speeds can be compared

graph = gridplot([[plot1, plot2]])

output_file("outbreak_curves.html")
show(graph)