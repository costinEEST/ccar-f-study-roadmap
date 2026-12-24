// Open the exam guide from pdfs/ when scripts/setup.sh has saved it there. Online, the links go to the official file.
if (!location.hostname.endsWith('.github.io')) {
  const s = document.createElement('script');
  s.src = 'pdfs/ready.js';
  s.onload = () => {
    if (!window.localGuide) return;
    document.querySelectorAll('a[href*="Foundations+Exam+Guide"]').forEach(a => { a.href = 'pdfs/exam-guide-v1.2.pdf' + a.hash });
  };
  document.head.append(s);
}
