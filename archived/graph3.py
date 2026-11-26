from bokeh.plotting import figure, show
from bokeh.layouts import gridplot
from bokeh.io import output_file
import numpy as np

NAMES = {"original_covid": "Original COVID-19", "omicron": "Omicron"}
COLORS = {"original_covid": "#257de0", "omicron": "#f47230"}
HISTOGRAM_RATES = {"original_covid": [0, 35, 65], "omicron": [0, 70, 95]}

print("Rates shown per disease:", HISTOGRAM_RATES)

hist_rows = []
for disease in NAMES:
    row = []
    for vax in HISTOGRAM_RATES[disease]:
        filename = "infected/" + disease + "_vax" + str(vax) + "_eff100.txt"
        file = open(filename, "r")
        percents = []
        for line in file:
            if line.strip():
                percents.append(float(line.strip()) * 100)
        file.close()

        print(NAMES[disease] + ", " + str(vax) + "% vaccinated: " + str(len(percents)) + " trials, range " + str(round(min(percents), 1)) + "% to " + str(round(max(percents), 1)) + "% infected")

        hist = np.histogram(percents, bins=10, range=(0, 100))
        yVals = hist[0]
        xVals = hist[1]
        xBarWidth = xVals[1] - xVals[0]
        xVals = xVals + xBarWidth / 2
        xVals = xVals[0:-1]

        f = figure(
            title=NAMES[disease] + ", " + str(vax) + "% vaccinated",
            x_axis_label="Unvaccinated cells infected (%)",
            y_axis_label="Number of trials",
            width=300,
            height=280
        )
        f.vbar(x=xVals, width=xBarWidth, top=yVals, line_color="white", fill_color=COLORS[disease])
        row.append(f)
    hist_rows.append(row)

hist_grid = gridplot(hist_rows)

output_file("histograms.html", title="Outbreak size histograms")
show(hist_grid)