// The buyer page and the seller's cover sheets run the same scoring and chart code.
function createReport(config) {
  "use strict";
  const svgNamespace = "http://www.w3.org/2000/svg";
  const usesRadar = config.mode === "quiz" &&
    (config.chart ? config.chart === "radar" : config.theme === "dark-radar");

  function calculateScores(answers) {
    return Object.fromEntries(config.dimensions.map(({ id }) => {
      let lower = 0;
      let upper = 0;
      let actual = 0;
      for (const [index, question] of config.questions.entries()) {
        const values = question.choices.map(choice => choice.scores[id] ?? 0);
        lower += Math.min(...values);
        upper += Math.max(...values);
        actual += values[answers[index]];
      }
      return [id, Math.round(100 * (actual - lower) / (upper - lower))];
    }));
  }

  function rankedResults(scores) {
    return config.results
      .map((result, index) => ({
        result, index,
        distance: config.dimensions.reduce((sum, { id }) => sum + (scores[id] - result.profile[id]) ** 2, 0),
      }))
      .sort((a, b) => a.distance - b.distance || a.index - b.index)
      .map(item => item.result);
  }

  function exampleChoices() {
    return config.questions.map(({ choices }, i) =>
      config.exampleAnswers ? config.exampleAnswers.charCodeAt(i) - 65 : i % choices.length);
  }

  function evaluate(answers = exampleChoices()) {
    const scores = calculateScores(answers);
    const [result, nextResult] = rankedResults(scores);
    return { scores, result, nextResult };
  }

  function svg(tag, attributes = {}) {
    const element = document.createElementNS(svgNamespace, tag);
    for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
    return element;
  }

  function radar(scores) {
    const chart = svg("svg", { viewBox: "0 0 380 250", class: "radar" });
    chart.setAttribute("role", "img");
    chart.setAttribute("aria-label", "各维度分布雷达图，下方提供文字分数");

    const angle = i => -Math.PI / 2 + i * 2 * Math.PI / config.dimensions.length;
    const point = (i, radius) => [
      190 + Math.cos(angle(i)) * radius,
      125 + Math.sin(angle(i)) * radius,
    ];
    const polygon = radii => radii.map((radius, i) => point(i, radius).join(",")).join(" ");
    for (const level of [30, 57, 84]) {
      chart.append(svg("polygon", {
        points: polygon(config.dimensions.map(() => level)),
        fill: "none", stroke: "currentColor", "stroke-opacity": ".28",
      }));
    }
    config.dimensions.forEach((dimension, index) => {
      const [x, y] = point(index, 84);
      chart.append(svg("line", {
        x1: 190, y1: 125, x2: x, y2: y, stroke: "currentColor", "stroke-opacity": ".29",
      }));
      const [lx, ly] = point(index, 104);
      const label = svg("text", {
        x: lx, y: ly, "text-anchor": "middle", "dominant-baseline": "middle",
        fill: "currentColor", "font-size": "12",
      });
      label.textContent = dimension.label;
      chart.append(label);
    });
    chart.append(svg("polygon", {
      points: polygon(config.dimensions.map(dimension => scores[dimension.id] * .84)),
      fill: "currentColor", "fill-opacity": ".26", stroke: "currentColor", "stroke-width": "2",
    }));
    return chart;
  }

  return { evaluate, radar, usesRadar };
}
