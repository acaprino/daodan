window.addEventListener('DOMContentLoaded', () => {
  const input = document.querySelector('#greet-input');
  const msg = document.querySelector('#greet-msg');
  document.querySelector('#greet-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    msg.textContent = await window.go.main.App.Greet(input.value);
  });
});
