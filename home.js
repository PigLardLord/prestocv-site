// The CV slides onto the page and the clip holds it (home.css). On a phone, where most of the sheet is below the fold, it waits at the edge until half of it is in view.
{
  const cv = document.getElementById('cv'), box = cv.getBoundingClientRect();
  if (box.top + box.height / 2 > innerHeight && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
    cv.classList.add('wait');
    const seen = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      cv.classList.remove('wait');
      seen.disconnect();
    }, { threshold: .5 });
    seen.observe(cv);
  }
}
// The taste of what comes next: each answer writes its line on the sheet, or leaves it out. The words are in the page.
{
  const demo = document.getElementById('try'), lines = [...demo.querySelectorAll('.lines li')];
  const question = demo.querySelector('.question'), said = demo.querySelector('.said'), answers = demo.querySelector('.answers');
  const words = demo.dataset, first = answers.innerHTML;
  let at = 0;
  const start = () => {
    at = 0;
    lines.forEach(line => { line.className = ''; });
    question.textContent = lines[0].dataset.question;
    said.textContent = words.start;
    answers.innerHTML = first;
  };
  answers.addEventListener('click', event => {
    const answer = event.target.dataset.answer;
    if (!answer) return;
    if (answer === 'again') { start(); answers.firstElementChild.focus(); return; }
    lines[at].className = answer;
    said.textContent = words[answer];
    at += 1;
    if (at < lines.length) { question.textContent = lines[at].dataset.question; return; }
    question.textContent = lines.some(line => line.className === 'yes') ? words.kept : words.none;
    const again = document.createElement('button');
    again.type = 'button'; again.dataset.answer = 'again'; again.textContent = words.again;
    answers.replaceChildren(again);
    again.focus();
  });
  start();
}
