document.addEventListener('DOMContentLoaded', function () {
var button = document.querySelector('.navbar-toggler');
var menu = document.getElementById('navbarResponsive');
if (!button || !menu) return;
button.addEventListener('click', function () {
var open = menu.classList.toggle('show');
button.setAttribute('aria-expanded', String(open));
});
menu.querySelectorAll('a').forEach(function (link) {
link.addEventListener('click', function () {
menu.classList.remove('show');
button.setAttribute('aria-expanded', 'false');
});
});
});
