// The simulator: the same word model as Python, running on the page.
// Called by the page after page.js; tests/test_docs.py runs the first part in Node.
// Returns nothing on the page; Reader.rate() returns stars, chances, doubt and the push of each term.
//   text -> terms -> weight x push -> sum -> four cuts -> chances -> stars, or "ask a person"

// The arithmetic lives in one object, so that a test can use it without a page.
const Reader = (() => {
  // Same cleaning as plain() in words.py of the package.
  const words = (text) => {
    // Lower case, then letters apart from their accents, then the accents go away.
    const bare = text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    // Letters and digits only; no match gives an empty list.
    return bare.match(/[a-z0-9]+/g) ?? [];
  };
  // Same order as terms() in Python: single words first, then neighbours.
  const terms = (list) => [...list, ...list.slice(1).map((word, index) => `${list[index]} ${word}`)];
  // The logistic curve turns a distance into a chance.
  const curve = (value) => 1 / (1 + Math.exp(-value));
  // Same steps as WordModel.rate() in models.py.
  const rate = (model, text) => {
    // The words of the reader.
    const list = words(text);
    // How often each known term appears.
    const counts = new Map();
    // Object.hasOwn avoids names such as "constructor" that every object has.
    for (const term of terms(list)) if (Object.hasOwn(model.terms, term)) counts.set(term, (counts.get(term) ?? 0) + 1);
    // Rare terms weigh more, and repeated terms weigh a little more.
    const raw = [...counts].map(([term, count]) => [term, (1 + Math.log(count)) * model.terms[term][0]]);
    // The length of the text must not decide; one avoids a division by zero.
    const length = Math.hypot(...raw.map(([, weight]) => weight)) || 1;
    // The push of a term is its weight times what training learned.
    const pushes = raw.map(([term, weight]) => [term, (weight / length) * model.terms[term][1]]);
    // The sum is one place on a line.
    const score = pushes.reduce((sum, [, push]) => sum + push, 0);
    // Chance of "at most k stars" for each cut; five or fewer is certain.
    const below = [...model.cuts.map((cut) => curve(cut - score)), 1];
    // Neighbours subtracted give the chance of each star.
    const chances = below.map((value, index) => value - (index ? below[index - 1] : 0));
    // The middle star has the smallest average miss.
    const stars = below.findIndex((value) => value >= 0.5) + 1;
    // The miss that the model itself expects.
    const doubt = chances.reduce((sum, chance, index) => sum + chance * Math.abs(index + 1 - stars), 0);
    // Share of single words that training has seen.
    const known = list.length ? list.filter((word) => Object.hasOwn(model.terms, word)).length / list.length : 0;
    // Everything that the page shows.
    return { stars, chances, doubt, known, score, pushes };
  };
  // Same rule as answers() in metrics.py.
  const answers = (rating, limit) => rating.known > 0 && rating.doubt <= limit;
  // Words are needed by the page to mark the unknown ones.
  return { words, rate, answers };
})();

// Node has no document, so this part runs only on the page.
if (typeof document !== "undefined") {
  // Short name for finding one element of the simulator.
  const find = (id) => document.getElementById(id);
  // Both models travel inside the page, so no request is needed.
  const models = JSON.parse(find("sim-models").textContent);
  // The page exists in two languages, and the script serves both.
  const language = document.documentElement.lang;
  // The English sentence and the Portuguese one stand side by side, so nobody updates only one.
  const say = (english, portuguese) => (language === "pt-BR" ? portuguese : english);
  // Two decimals with the separator of the language.
  const nice = (value) => value.toLocaleString(language, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  // Creates an element with text; textContent never runs what the reader typed.
  const make = (tag, text, name = "") => Object.assign(document.createElement(tag), { textContent: text, className: name });
  // Shows a push with its sign, so direction does not depend on colour.
  const signed = (value) => (value < 0 ? "\u2212" : "+") + nice(Math.abs(value));

  // Name of the button, review, lesson, and whether the leaked model starts.
  const examples = [
    // A clear case comes first, so the reader learns the picture.
    [say("Clear praise", "Elogio claro"), "amei demais, recomendo muito", say("Meaning: I loved it, highly recommended. A clear text, and the model is right to be sure.", "Texto claro: o modelo está certo em ter certeza."), false],
    // One "not" is too weak against a learned praise.
    [say("Negation trap", "Armadilha da negação"), "não superou as expectativas", say("Meaning: it did not meet expectations. A person would give few stars. The model learned “superou as expectativas” (better than expected) as praise, and one “não” (not) is too weak to turn it. It is wrong and sure.", "Uma pessoa daria poucas estrelas. O modelo aprendeu “superou as expectativas” como elogio, e um “não” é fraco demais para virar o sentido. Ele erra com certeza."), false],
    // Praise with a condition that turns it.
    [say("Irony trap", "Armadilha da ironia"), "recomendo muito, se você odeia a pessoa", say("Meaning: highly recommended, if you hate the person. A person would give one star. The model adds up words and finds praise.", "Uma pessoa daria uma estrela. O modelo soma palavras e encontra elogio."), false],
    // A word that exists only in the test side.
    [say("New word", "Palavra nova"), "o acabamento é impecável", say("Meaning: the finish is flawless. “Impecável” (flawless) appears only in reviews of new products, so the honest model asks a person. Switch the leaked model on and the same text becomes easy.", "“Impecável” só aparece em avaliações de produtos novos, então o modelo honesto pede ajuda a uma pessoa. Ligue o modelo com vazamento e o mesmo texto fica fácil."), false],
    // A name without an opinion.
    [say("Leaked product", "Produto vazado"), "comprei o guronero", say("Meaning: I bought the guronero, an invented product. There is no opinion here. The leaked model has read the reviews of this test product, so the name alone lowers its best guess.", "Não há opinião neste texto, e o guronero é um produto inventado. O modelo com vazamento já leu as avaliações deste produto de teste, então só o nome derruba o palpite."), true],
    // The case in which the first version still answered.
    [say("No evidence", "Sem evidência"), "lorem ipsum", say("No word of this text was seen in training. The first version of this case still gave a rating.", "Nenhuma palavra deste texto apareceu no treino. A primeira versão deste caso dava uma nota mesmo assim."), false],
  ];

  // The line with four cuts and the mark of the text.
  const drawLine = (model, rating) => {
    // Scores outside the picture stay at the edge.
    const place = (score) => `left:${Math.min(98, Math.max(2, 50 + score * 9))}%`;
    // The cuts of the chosen model.
    const cuts = model.cuts.map((cut) => Object.assign(make("i", ""), { style: place(cut) }));
    // Old marks disappear in the same step.
    find("sim-line").replaceChildren(...cuts, Object.assign(make("b", "\u25c6"), { style: place(rating.score) }));
  };

  // One bar per star, with its number for people who do not see the length.
  const drawChances = (rating) => {
    // Five rows in the order of the scale.
    const rows = rating.chances.map((chance, index) => {
      // The row of the given star is marked.
      const row = make("li", "", index + 1 === rating.stars ? "given" : "");
      // The bar takes its width from the chance.
      const bar = Object.assign(make("i", ""), { style: `width:${(chance * 100).toFixed(1)}%` });
      // Star, bar and number, side by side.
      row.append(make("span", `${index + 1}\u2605`), bar, make("span", `${Math.round(chance * 100)}%`));
      // Hand the row to the list.
      return row;
    });
    // Replace all rows at once.
    find("sim-chances").replaceChildren(...rows);
  };

  // The reasons, strongest first, and the words that the model has never seen.
  const drawWords = (model, rating, text) => {
    // The eight strongest terms explain nearly all of the answer.
    const strong = [...rating.pushes].sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 8);
    // The class gives the colour; the sign and the arrow give the same news.
    const chips = strong.map(([term, push]) => make("li", `${push < 0 ? "\u2193" : "\u2191"} ${term} ${signed(push)}`, push < 0 ? "down" : "up"));
    // A set removes repeated words.
    const strange = [...new Set(Reader.words(text))].filter((word) => !Object.hasOwn(model.terms, word));
    // Unknown words push nothing, and the reader should see that.
    chips.push(...strange.map((word) => make("li", `? ${word}`, "unknown")));
    // An empty text gets a sentence instead of an empty box.
    find("sim-words").replaceChildren(...(chips.length ? chips : [make("li", say("no words yet", "ainda sem palavras"))]));
  };

  // One function reads the controls and writes the whole answer.
  const show = () => {
    // The text as typed.
    const text = find("sim-text").value;
    // Which model answers.
    const leaked = find("sim-leaked").checked;
    // The doubt that the reader accepts.
    const limit = Number(find("sim-limit").value);
    // The chosen model and the other one.
    const [model, second] = leaked ? [models.leaked, models.honest] : [models.honest, models.leaked];
    // Both rate the same text, so the page can compare them.
    const [rating, other] = [Reader.rate(model, text), Reader.rate(second, text)];
    // The rule that protects the customer.
    const answered = Reader.answers(rating, limit);
    // Stars drawn as text, filled and empty.
    const drawn = "\u2605".repeat(rating.stars) + "\u2606".repeat(5 - rating.stars);
    // The verdict in words or in stars.
    find("sim-verdict").textContent = answered ? drawn : say("Ask a person", "Pergunte a uma pessoa");
    // The best guess stays visible when the model does not answer.
    const guess = say(`${answered ? "Answer" : "Best guess"}: ${rating.stars} of 5.`, `${answered ? "Resposta" : "Melhor palpite"}: ${rating.stars} de 5.`);
    // The numbers behind the verdict.
    const reason = say(`Expected miss in stars: ${nice(rating.doubt)}. Known words: ${Math.round(rating.known * 100)}%.`, `Erro esperado em estrelas: ${nice(rating.doubt)}. Palavras conhecidas: ${Math.round(rating.known * 100)}%.`);
    // Without evidence there is no guess at all.
    const nothing = say("No known word: any number here would only be the average.", "Nenhuma palavra conhecida: qualquer nota aqui seria só a média.");
    // One paragraph for the reader.
    find("sim-reason").textContent = rating.known ? `${guess} ${reason}` : nothing;
    // The number beside the slider.
    find("sim-limit-value").textContent = nice(limit);
    // The other model shows what the leak changes.
    find("sim-other").textContent = say(`Best guess of the ${leaked ? "honest" : "leaked"} model: ${other.stars} of 5, with an expected miss of ${nice(other.doubt)}.`, `Melhor palpite do modelo ${leaked ? "honesto" : "com vazamento"}: ${other.stars} de 5, com erro esperado de ${nice(other.doubt)}.`);
    // The place on the line.
    drawLine(model, rating);
    // Chances of the five stars.
    drawChances(rating);
    // Reasons and unknown words.
    drawWords(model, rating, text);
  };

  // Marks the pressed example, or none.
  const press = (chosen) => {
    // Screen readers announce which example is active.
    for (const button of find("sim-examples").children) button.setAttribute("aria-pressed", String(button === chosen));
  };

  // The slider starts at the limit that Python chose.
  find("sim-limit").value = models.limit;
  // Each example becomes a button.
  for (const [name, review, lesson, leaked] of examples) {
    // A real button works from the keyboard.
    const button = Object.assign(make("button", name), { type: "button" });
    // A press replaces the text and explains what to look at.
    button.addEventListener("click", () => {
      // Portuguese text, as a customer would write it.
      find("sim-text").value = review;
      // The example about the leak switches the model itself.
      find("sim-leaked").checked = leaked;
      // Meaning and lesson.
      find("sim-meaning").textContent = lesson;
      // Show which example is active.
      press(button);
      // Show the new answer.
      show();
    });
    // In the order of the list.
    find("sim-examples").append(button);
  }
  // Typing makes the lesson of the example wrong, so it is removed.
  find("sim-text").addEventListener("input", () => {
    // No example is active any more.
    press(null);
    // The reader now writes an own text.
    find("sim-meaning").textContent = say("Your own text. The model knows only the words of the synthetic shop.", "Seu próprio texto. O modelo só conhece as palavras da loja sintética.");
  });
  // Text, switch and slider all lead to the same function.
  for (const id of ["sim-text", "sim-leaked", "sim-limit"]) find(id).addEventListener("input", show);
  // The first example is there when the page opens.
  find("sim-examples").firstElementChild.click();
}
