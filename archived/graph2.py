from bokeh.plotting import figure, show
from bokeh.layouts import gridplot
from bokeh.io import output_file
import numpy as np

R0 = {"original_covid": 2.79, "omicron": 8.2}
EFFECTIVENESS = {"original_covid": [100, 86], "omicron": [100, 44]}
VAX_RATES = list(range(0, 100, 5))
NAMES = {"original_covid": "Original COVID-19", "omicron": "Omicron"}
COLORS = {"original_covid": "#257de0", "omicron": "#f47230"}
GRAY = "#8c8c8c"

print("Looking in patient_zero/ for " + str(len(VAX_RATES)) + " vaccination rates per setting")

results = {}
for disease in R0:
    for effectiveness in EFFECTIVENESS[disease]:
        avg_patient_zero = []
        for vax in VAX_RATES:
            filename = "patient_zero/" + disease + "_vax" + str(vax) + "_eff" + str(effectiveness) + ".txt"
            try:
                file = open(filename, "r")
                data = []
                for line in file:
                    if line.strip():
                        data.append(float(line.strip()))
                file.close()
            except FileNotFoundError:
                print("Error: Could not find " + filename + ".")
                data = []
            if len(data) == 0:
                avg_patient_zero.append(float("nan"))
            else:
                avg_patient_zero.append(np.mean(data))
        results[(disease, effectiveness)] = avg_patient_zero
        print(NAMES[disease] + ", " + str(effectiveness) + "% vaccine: Re at 0% vax = " + str(round(avg_patient_zero[0], 2)))
        print("  Re at 95% vax = " + str(round(avg_patient_zero[-1], 2)))

re_plots = []
for disease in R0:
    f = figure(
        title=NAMES[disease] + ": cells infected by patient zero (Re)",
        x_axis_label="Cells vaccinated (%)",
        y_axis_label="Average cells infected by patient zero",
        width=475,
        height=400,
        tooltips=[("vaccinated", "@x%"), ("Re", "@y{0.00}")]
    )
    for effectiveness in EFFECTIVENESS[disease]:
        measured = results[(disease, effectiveness)]
        if effectiveness == 100:
            style = "solid"
        else:
            style = "dashed"
        f.line(VAX_RATES, measured, color=COLORS[disease], line_dash=style,
               line_width=2, legend_label="Measured, " + str(effectiveness) + "% vaccine")
        f.scatter(VAX_RATES, measured, color=COLORS[disease], size=8,
                  legend_label="Measured, " + str(effectiveness) + "% vaccine")

        theory = []
        for vax in VAX_RATES:
            theory.append(R0[disease] * (1 - vax / 100 * effectiveness / 100))
        f.line(VAX_RATES, theory, color=GRAY, line_dash=style, line_width=1.5,
               legend_label="Theory, " + str(effectiveness) + "% vaccine")

        for i in range(len(VAX_RATES)):
            if measured[i] < 1:
                print(NAMES[disease] + ", " + str(effectiveness) + "% vaccine: measured Re drops below 1 at " + str(VAX_RATES[i]) + "% vaccinated")
                break

    f.line([0, 95], [1, 1], color=GRAY, line_dash="dotted", line_width=2,
           legend_label="Re = 1 (outbreaks shrink below this line)")
    f.add_layout(f.legend[0], "below")
    re_plots.append(f)

re_grid = gridplot([re_plots])

output_file("re_chart.html", title="Re by vaccination rate")
show(re_grid)