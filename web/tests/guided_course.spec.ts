import { expect, test } from 'playwright/test';

test('Lehrpfeile und Feldmarkierungen treffen das Brett bei Desktop- und Mobilbreite', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 1440, height: 980 });
  await page.goto('/tests/ui-preview.html?guided#wissen?course=ui-guided-course');
  await page.getByRole('button', { name: /^Abgelehntes Damengambit mit …e6/ }).click();
  const board = page.getByRole('img', { name: /^Abgelehntes Damengambit nach/ });

  async function checkMarks(highlight: string, field: string, arrow: string, from: string, to: string) {
    await expect(board.locator(`[data-annotation="${arrow}"]`)).toBeVisible();
    const points = await board.evaluate((element, marks) => {
      const svg = element.querySelector<SVGSVGElement>('svg.board-arrows')!;
      const marked = svg.querySelector<SVGRectElement>(`[data-annotation="${marks.highlight}"]`)!;
      const line = svg.querySelector<SVGLineElement>(`[data-annotation="${marks.arrow}"] line`)!;
      const center = (square: string) => {
        const rect = element.querySelector(`[data-square="${square}"]`)!.getBoundingClientRect();
        return { x: rect.x + rect.width / 2, y: rect.y + rect.height / 2, size: rect.width };
      };
      const point = (x: number, y: number) => new DOMPoint(x, y).matrixTransform(svg.getScreenCTM()!);
      const distance = (x: number, y: number, square: string) => {
        const projected = point(x, y);
        const actual = center(square);
        return Math.hypot(projected.x - actual.x, projected.y - actual.y) / actual.size;
      };
      const boardBounds = element.getBoundingClientRect();
      const overlayBounds = svg.getBoundingClientRect();
      return {
        leftOffset: Math.abs(overlayBounds.left - boardBounds.left - element.clientLeft),
        topOffset: Math.abs(overlayBounds.top - boardBounds.top - element.clientTop),
        highlightOffset: distance(marked.x.baseVal.value + marked.width.baseVal.value / 2,
          marked.y.baseVal.value + marked.height.baseVal.value / 2, marks.field),
        arrowStartOffset: distance(line.x1.baseVal.value, line.y1.baseVal.value, marks.from),
        arrowEndOffset: distance(line.x2.baseVal.value, line.y2.baseVal.value, marks.to),
      };
    }, { highlight, field, arrow, from, to });
    expect(points.leftOffset).toBeLessThan(1);
    expect(points.topOffset).toBeLessThan(1);
    expect(points.highlightOffset).toBeLessThan(0.02);
    expect(points.arrowStartOffset).toBeLessThan(0.25);
    expect(points.arrowEndOffset).toBeLessThan(0.25);
  }

  await checkMarks('e6-block', 'e6', 'e6-support', 'e6', 'd5');
  await board.screenshot({ path: testInfo.outputPath('bauerne6-desktop.png') });
  await page.getByRole('button', { name: 'Variante ansehen' }).click();
  await page.getByRole('button', { name: 'Läuferidee ansehen' }).click();
  await checkMarks('queen-behind', 'd8', 'pin', 'g5', 'f6');
  await page.setViewportSize({ width: 390, height: 844 });
  await checkMarks('queen-behind', 'd8', 'pin', 'g5', 'f6');
  await board.screenshot({ path: testInfo.outputPath('fesselung-mobil.png') });
  await page.getByRole('button', { name: 'Zurück', exact: true }).click();
  await page.getByRole('button', { name: 'Zurück', exact: true }).click();
  await checkMarks('e6-block', 'e6', 'e6-support', 'e6', 'd5');
});

test('Der Abtausch spielt beide Schläge am richtigen Brettfeld und lässt sich wiederholen', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/tests/ui-preview.html?guided#wissen?course=ui-guided-course');
  await page.getByRole('button', { name: /^Abgelehntes Damengambit mit …e6/ }).click();
  const lesson = page.getByRole('region', { name: 'Brettlektion zum Läufer' });
  const square = (name: string) => lesson.locator(`[data-square="${name}"]`);
  const capture = '[data-square="c4"] .white-piece[data-moving-to="d5"]';
  const recapture = '[data-square="e6"] .black-piece[data-moving-to="d5"]';
  await page.getByRole('button', { name: 'Variante ansehen' }).click();
  const travel = await page.waitForFunction(selector => {
    const piece = document.querySelector(selector);
    const animation = piece?.getAnimations()[0];
    if (!piece || !animation) return;
    animation.finish();
    const rect = piece.getBoundingClientRect();
    const target = piece.closest('.theory-board')!.querySelector('[data-square="d5"]')!;
    const field = target.getBoundingClientRect();
    return {
      offset: Math.hypot(rect.x + rect.width / 2 - field.x - field.width / 2,
        rect.y + rect.height / 2 - field.y - field.height / 2),
      hasBlackPawn: !!target.querySelector('.black-piece'),
    };
  }, capture);
  const { offset, hasBlackPawn } = await travel.jsonValue();
  expect(offset).toBeLessThan(2);
  expect(hasBlackPawn).toBeTruthy();
  await page.waitForFunction(selector => document.querySelector(selector) &&
    document.querySelector('[data-square="d5"] .white-piece'), recapture);
  await expect(page.getByRole('heading', { name: 'Die Abtauschvariante entsteht' })).toBeVisible();
  await expect(square('d5').locator('.black-piece')).toBeVisible();
  await expect(square('e6').locator('.piece')).toHaveCount(0);

  await page.emulateMedia({ reducedMotion: 'reduce' });
  let recordAnimation: (value: string) => void = () => {};
  const replayAnimation = new Promise<string>(resolve => { recordAnimation = resolve; });
  await page.exposeFunction('recordReplayAnimation', recordAnimation);
  await lesson.locator('.theory-board').evaluate(board => {
    const observer = new MutationObserver(() => {
      const piece = board.querySelector('[data-moving-to]');
      if (!piece) return;
      observer.disconnect();
      const exposed = window as Window & { recordReplayAnimation?: (value: string) => void };
      exposed.recordReplayAnimation?.(getComputedStyle(piece).animationName);
    });
    observer.observe(board, { childList: true, subtree: true });
  });
  await page.getByRole('button', { name: 'Übergang wiederholen' }).click();
  expect(await replayAnimation).toBe('none');
  await page.getByRole('button', { name: 'Zur Endstellung' }).click();
  await expect(square('d5').locator('.black-piece')).toBeVisible();
  await expect(square('e6').locator('.piece')).toHaveCount(0);
});

test('Geführter Kurs wechselt zwischen Lernen und Anwenden, merkt Korrekturen und setzt nach Neuladen fort', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 1440, height: 980 });
  await page.goto('/tests/ui-preview.html?guided#wissen');
  await page.getByRole('button', { name: 'Lernpfad öffnen', exact: true }).click();
  const progress = page.getByRole('progressbar', { name: 'Fortschritt im Kapitel' });
  await expect(progress).toHaveAttribute('value', '0');
  await expect(page.getByRole('button', { name: /Die Aufgaben der Läufer vergleichen/ })).toBeDisabled();
  await expect(page.getByRole('button', { name: /Hauptlinie|Die Idee verstehen/ })).toHaveCount(0);
  await expect(page.getByRole('navigation', { name: 'Kapitelnavigation' })).toHaveCount(0);
  await page.screenshot({ path: testInfo.outputPath('guided-overview.png'), fullPage: true });
  await page.getByRole('button', { name: 'Lernpfad starten' }).click();
  await expect(page.getByLabel('Zug-für-Zug-Erklärung')).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Was bietet Weiß an?' })).toBeVisible();
  await page.getByRole('heading', { name: 'Die Grundidee des Damengambits' }).press('ArrowRight');
  await expect(page.getByRole('heading', { name: '1.d4 · Weiß nimmt Einfluss auf das Zentrum' })).toBeVisible();
  await page.getByRole('button', { name: 'Nächsten Zug zeigen' }).click();
  await expect(page.getByRole('heading', { name: '1…d5 · Schwarz hält dagegen' })).toBeVisible();
  await page.getByRole('button', { name: 'Nächsten Zug zeigen' }).click();
  await expect(page.getByRole('heading', { name: '2.c4 · Weiß greift d5 an' })).toBeVisible();
  await expect(page.getByText('…dxc4 · Angenommen')).toBeVisible();
  await expect(page.getByText('…e6 · Abgelehnt')).toBeVisible();
  await expect(page.getByText('…c6 · Slawisch')).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('guided-theory.png'), fullPage: true });
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(progress).toHaveAttribute('value', '1');
  await expect(page.getByRole('heading', { name: 'Abgelehntes Damengambit mit …e6' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Schwarz stützt d5 mit …e6' })).toBeVisible();
  await expect(page.getByText(/e6 steht dem Läufer im Weg\./)).toBeVisible();
  await expect(page.getByRole('radio')).toHaveCount(0);
  await page.getByRole('button', { name: 'Variante ansehen' }).click();
  await expect(page.getByRole('heading', { name: 'Die Abtauschvariante entsteht' })).toBeVisible();
  await page.getByRole('button', { name: 'Läuferidee ansehen' }).click();
  await expect(page.getByRole('heading', { name: 'Weiß bindet den Springer' })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('bishop-lesson.png'), fullPage: true });
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(page.getByRole('heading', { name: 'Aufgabe 1 von 1' })).toBeVisible();
  const board = page.getByRole('group', { name: 'Aufgabenbrett' });
  await board.getByRole('button', { name: 'g5', exact: true }).click();
  await board.getByRole('button', { name: 'd8', exact: true }).click();
  await expect(page.getByText('Für die Korrektur vorgemerkt')).toBeVisible();
  await page.getByRole('button', { name: 'Zur Auswertung' }).click();
  await expect(page.getByRole('heading', { name: 'Auswertung der Etappe' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Aufgabe wiederholen' })).toBeVisible();
  await page.getByRole('button', { name: 'Aufgabe wiederholen' }).click();
  await board.getByRole('button', { name: 'g5', exact: true }).click();
  await board.getByRole('button', { name: 'f6', exact: true }).click();
  await expect(page.getByText('Richtig', { exact: true })).toBeVisible();
  await expect(page.getByText('Richtig gelöst · ohne Hilfe', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Zurück zur Auswertung' }).click();
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(page.getByRole('heading', { name: 'Slawische Verteidigung mit …c6' })).toBeVisible();
  await expect(page.getByText(/c6 deckt d5 und lässt e6 frei\./)).toBeVisible();
  await page.getByRole('button', { name: 'Variante ansehen' }).click();
  await page.waitForFunction(() => document.querySelector('[data-square="d5"] .black-piece[data-moving-to="c4"]'));
  await page.getByRole('button', { name: 'Läuferidee ansehen' }).click();
  await page.waitForFunction(() => document.querySelector('[data-square="c8"] .black-piece[data-moving-to="f5"]'));
  await expect(page.getByRole('heading', { name: 'Erst …Lf5, dann …e6' })).toBeVisible();
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(page.getByRole('heading', { name: 'Pop-Quiz: Die Variante erkennen' })).toBeVisible();
  await page.getByRole('button', { name: 'Slawische Verteidigung', exact: true }).click();
  await expect(page.getByText('Richtig.', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Nächste Stellung' }).click();
  await page.getByRole('button', { name: 'Abgelehntes Damengambit', exact: true }).click();
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(page.getByRole('group', { name: 'Welche Aufgabe hat der Läufer in den beiden Beispielen?' })).toBeVisible();
  await expect(page.getByRole('img', { name: 'Abgelehntes Damengambit', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Slawisch · …Lf5' }).click();
  await expect(page.getByRole('img', { name: 'Slawische Verteidigung', exact: true })).toBeVisible();
  await page.getByRole('radio', { name: /Weiß fesselt mit Lg5/ }).check();
  await page.getByRole('button', { name: 'Antwort prüfen' }).click();
  await expect(page.getByText('Richtig.', { exact: true })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('bishop-transfer.png'), fullPage: true });
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(page.getByRole('heading', { name: 'Kapitel abgeschlossen' })).toBeVisible();
  await expect(progress).toHaveAttribute('value', '6');
  await page.getByRole('button', { name: 'Weiterlernen', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Die Idee verstehen' })).toBeVisible();
  await page.reload();
  await expect(progress).toHaveAttribute('value', '0');
  await page.getByText('Fortschritt und Feedback-Einstellungen', { exact: true }).click();
  await expect(page.getByText('86 % (6/7)', { exact: true })).toBeVisible();
  await expect(page.getByText('25 %', { exact: true })).toBeVisible();
  await expect(page.getByLabel('Ton und Vibration bei Antworten')).not.toBeChecked();
  await page.getByRole('button', { name: 'Weiterlernen', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Die Idee verstehen' })).toBeVisible();
  await page.getByRole('button', { name: 'Kapitel beginnen', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Der Abtausch beginnt auf d5' })).toBeVisible();
  await expect(progress).toHaveAttribute('value', '1');
});

test('Karlsbader Brettlektion bereitet den Minderheitsangriff vor der ersten Übung vor', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/tests/ui-preview.html?guided#wissen?course=ui-guided-course');
  await page.getByRole('combobox', { name: 'Kapitel', exact: true }).selectOption('CH02');
  await expect(page.getByRole('button', { name: /^Den Minderheitsangriff erkennen/ })).toBeDisabled();
  await page.getByRole('button', { name: /^Die Idee verstehen/ }).click();
  await page.getByRole('button', { name: 'Kapitel beginnen' }).click();
  const lesson = page.getByRole('region', { name: 'Karlsbader Struktur und Minderheitsangriff' });
  await lesson.getByRole('button', { name: 'Abtausch zeigen' }).click();
  await expect(lesson.getByText('4.cxd5 · 4…exd5')).toBeVisible();
  await lesson.getByRole('button', { name: 'Entwickelte Stellung ansehen' }).click();
  await expect(lesson.getByRole('heading', { name: 'Zwei Bauern gegen drei am Damenflügel' })).toBeVisible();
  const position = await lesson.locator('.theory-board [data-square]').evaluateAll(squares => squares.map(square =>
    [square.getAttribute('data-square'), square.querySelector('.piece')?.outerHTML ?? '']));

  await lesson.getByRole('button', { name: 'b4–b5 nachspielen' }).click();
  await expect(lesson.getByRole('heading', { name: 'Von b5 aus gerät c6 unter Druck' })).toBeVisible();
  await expect(lesson.locator('[data-square="b5"] .white-piece')).toBeVisible();
  await expect(lesson.locator('[data-annotation="karlsbad-concrete_attack-c6"]')).toBeVisible();
  await lesson.getByRole('button', { name: 'Abtausch auf c6 zeigen' }).click();
  await expect(lesson.getByRole('heading', { name: 'Auf c6 bleibt ein angreifbarer Bauer' })).toBeVisible();
  await expect(lesson.locator('[data-square="c6"] .black-piece')).toBeVisible();
  await expect(lesson.locator('[data-square="b7"] .piece')).toHaveCount(0);
  await lesson.getByRole('button', { name: 'Schwarzes Gegenspiel ansehen' }).click();
  await expect(lesson.locator('[data-square="b5"] .black-piece')).toBeVisible();
  await lesson.getByRole('button', { name: 'Zentrumsplan mit Se2 ansehen' }).click();
  await expect(lesson.locator('[data-square="e2"] .white-piece')).toHaveText('♞');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await lesson.getByRole('button', { name: 'Etappe abschließen' }).click();
  await expect(page.getByRole('heading', { name: 'Den Minderheitsangriff erkennen' })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Auf welchem Flügel/ })).toBeVisible();
  const board = page.getByRole('group', { name: 'Aufgabenbrett' });
  const exercisePosition = await board.getByRole('button').evaluateAll(squares => squares.map(square =>
    [square.getAttribute('aria-label'), square.querySelector('.piece')?.outerHTML ?? '']));
  expect(exercisePosition).toEqual(position);
  await board.getByRole('button', { name: 'b4', exact: true }).click();
  await expect(page.getByText('Richtig', { exact: true })).toBeVisible();
});

test('Persönlicher Lernfokus startet Übungen nach Plan und aktualisiert die Kompetenznachweise', async ({ page }) => {
  await page.goto('/tests/ui-preview.html?guided#wissen?course=ui-guided-course');
  const materials = page.getByText('Kursmaterial und weitere Übungen', { exact: true });
  const focus = page.locator('summary').filter({ hasText: /^Dein persönlicher Lernfokus$/ });
  await materials.click();
  await focus.click();
  await page.getByRole('button', { name: 'Lernplan erstellen' }).click();
  await expect(page.getByRole('heading', { name: 'Fesselung am Brett erkennen' })).toBeVisible();
  await expect(page.getByText('Stufe 0/5 beim Erstellen · aktuell 0/5')).toBeVisible();
  await page.getByRole('button', { name: 'Passende Übungen starten' }).click();
  await expect(page.getByText('Übung 1 von 2', { exact: true })).toBeVisible();
  await expect(page.getByRole('heading', { name: /Wähle den Pfeil des Läufers/ })).toBeVisible();
  const board = page.getByRole('group', { name: 'Aufgabenbrett' });
  await board.getByRole('button', { name: 'g5', exact: true }).click();
  await board.getByRole('button', { name: 'f6', exact: true }).click();
  await page.getByRole('button', { name: /Nächste Übung/ }).click();
  await expect(page.getByRole('heading', { name: /Entwickle eine schwarze Leichtfigur/ })).toBeVisible();
  await page.getByRole('button', { name: '← Zur Übersicht' }).click();

  await materials.click();
  await focus.click();
  await expect(page.getByText('Stufe 0/5 beim Erstellen · aktuell 3/5')).toBeVisible();
  await expect(page.getByText('1 Aufgabe seit Planbeginn bearbeitet · 1 selbstständig neu gelöst')).toBeVisible();
  await page.getByText('Kompetenzprofil ansehen', { exact: true }).click();
  const profile = page.getByRole('region', { name: 'Strategisches Kompetenzprofil' });
  await expect(profile.getByRole('meter')).toHaveCount(8);
  const skill = profile.getByRole('article').filter({ has: page.getByRole('heading', { name: 'Bedrohungserkennung', exact: true }) });
  await expect(skill.getByRole('meter')).toHaveAttribute('value', '3');
  await skill.getByText('1 Aufgabe bearbeitet', { exact: true }).click();
  await expect(skill.getByText('Richtig gelöst · ohne Hilfe')).toBeVisible();
});

test('Zugumstellung folgt auf zwei nachgespielte Wege; Matrix ist auf Mobilgeräten lesbar', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto('/tests/ui-preview.html?guided#wissen?course=ui-guided-course');
  await page.getByRole('combobox', { name: 'Kapitel', exact: true }).selectOption('CH02');
  await expect(page.getByRole('button', { name: /Zwei Zugfolgen zuordnen/ })).toBeDisabled();
  await page.getByText('Kursmaterial und weitere Übungen', { exact: true }).click();
  await page.getByText('Mechanismenmatrix', { exact: true }).click();
  const matrix = page.getByRole('region', { name: 'Mechanismenzuordnungen' });
  const characteristic = matrix.locator('.variant-matrix-cards').getByText('Charakteristisch', { exact: true }).first();
  await expect(characteristic).toHaveCSS('background-color', 'rgb(28, 60, 52)');
  await expect(characteristic).toHaveCSS('color', 'rgb(184, 245, 221)');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await matrix.screenshot({ path: testInfo.outputPath('comparison-matrix-mobile.png') });

  await page.getByRole('button', { name: /^Zwei Wege in dieselbe Stellung/ }).click();
  for (let i = 0; i < 6; i++) await page.getByRole('button', { name: 'Nächsten Halbzug zeigen' }).click();
  await page.getByRole('button', { name: 'Weg B nachspielen' }).click();
  for (let i = 0; i < 6; i++) await page.getByRole('button', { name: 'Nächsten Halbzug zeigen' }).click();
  await expect(page.getByText(/Das ist eine Zugumstellung/)).toBeVisible();
  await page.getByRole('button', { name: 'Etappe abschließen' }).click();
  await page.getByRole('checkbox', { name: '1. d4 d5 2. c4 e6 3. Sc3 Sf6' }).check();
  await page.getByRole('checkbox', { name: '1. d4 Sf6 2. c4 e6 3. Sc3 d5' }).check();
  await expect(page.getByRole('checkbox', { name: '1. d4 d5 2. c4 c6 3. Sf3 Sf6' })).toBeDisabled();
  await page.getByRole('button', { name: 'Antwort prüfen' }).click();
  await expect(page.getByText('Richtig.', { exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
  await page.screenshot({ path: testInfo.outputPath('transposition-quiz-mobile.png'), fullPage: true });
});

test('Kapitel und geführte Etappen sind auf einem schmalen Mobilbildschirm bedienbar', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto('/tests/ui-preview.html?guided#wissen?course=ui-guided-course');
  await page.getByRole('combobox', { name: 'Kapitel', exact: true }).selectOption('CH04');
  await expect(page.getByRole('button', { name: /Gegen Stockfish spielen/ })).toBeDisabled();
  await page.screenshot({ path: testInfo.outputPath('guided-mobile.png'), fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.getByRole('button', { name: /Hauptlinie/ }).first().click();
  await expect(page.getByLabel('Zug-für-Zug-Erklärung')).toBeVisible();
  await page.getByRole('button', { name: 'Nächsten Zug zeigen' }).click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  const y = await page.getByRole('progressbar', { name: 'Fortschritt im Kapitel' }).evaluate(node => {
    window.scrollBy(0, 900);
    return node.getBoundingClientRect().top;
  });
  expect(y).toBeGreaterThanOrEqual(0);
  expect(y).toBeLessThan(100);
});
