from bokeh.plotting import figure, show
from bokeh.io import output_file
import numpy as np

R0 = {"original_covid": 2.79, "omicron": 8.2}
EFFECTIVENESS = {"original_covid": [100, 86], "omicron": [100, 44]}
VAX_RATES = list(range(0, 100, 5))
NAMES = {"original_covid": "Original COVID-19", "omicron": "Omicron"}
COLORS = {"original_covid": "#257de0", "omicron": "#f47230"}

print("Vaccination rates tested:", VAX_RATES)

results = {}
for disease in R0:
    for effectiveness in EFFECTIVENESS[disease]:
        avg_infected = []
        for vax in VAX_RATES:
            filename = "infected/" + disease + "_vax" + str(vax) + "_eff" + str(effectiveness) + ".txt"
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
                avg_infected.append(float("nan"))
            else:
                avg_infected.append(np.mean(data) * 100)
        results[(disease, effectiveness)] = avg_infected
        print(NAMES[disease] + ", " + str(effectiveness) + "% vaccine: " + str(len(avg_infected)) + " vaccination rates averaged")
        print("  first 5 averages (%):", [round(float(x), 1) for x in avg_infected[:5]])

main = figure(
    title="Average outbreak size at each vaccination rate",
    x_axis_label="Cells vaccinated (%)",
    y_axis_label="Unvaccinated cells infected (%)",
    width=950,
    height=420,
    tooltips=[("vaccinated", "@x%"), ("infected", "@y{0.0}%")] # @x/y - reference data columns; {0.0} round to integer
)

for key in results:
    disease = key[0]
    effectiveness = key[1]
    infected = results[key]
    if effectiveness == 100:
        style = "solid"
        name = NAMES[disease] + ", 100% vaccine"
    else:
        style = "dashed"
        name = NAMES[disease] + ", " + str(effectiveness) + "% vaccine"
    main.line(VAX_RATES, infected, color=COLORS[disease], line_dash=style,
              line_width=2, legend_label=name)
    main.scatter(VAX_RATES, infected, color=COLORS[disease], size=8,
                 legend_label=name)

for key in results:
    disease = key[0]
    effectiveness = key[1]
    theory = (1 - 1 / R0[disease]) / (effectiveness / 100) * 100
    if theory <= 100:
        if effectiveness == 100:
            style = "solid"
        else:
            style = "dashed"
        name = "Theory: " + NAMES[disease] + ", " + str(effectiveness) + "% vaccine (" + str(round(theory)) + "%)"
        main.line([theory, theory], [0, 100], color=COLORS[disease],
                  line_dash=style, line_width=1, alpha=0.6, legend_label=name)

main.add_layout(main.legend[0], "right")

output_file("outbreak_size.html", title="Average outbreak size")
show(main)