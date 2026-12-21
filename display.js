'use strict';

const displayKey = 'koi-display';
const greetingHeading = document.querySelector('h1');
const pondSearch = document.querySelector('#search');
const greetingToggle = document.querySelector('#show-greeting');
const searchToggle = document.querySelector('#show-search');
const greetingOptions = document.querySelector('#greeting-options');

function readDisplay() {
  try {
    return JSON.parse(localStorage.getItem(displayKey)) || {};
  } catch {
    return {};
  }
}

let display = readDisplay();

function applyDisplay() {
  greetingHeading.hidden = display.greeting === false;
  pondSearch.hidden = display.search !== true;
  if (pondSearch.hidden) document.querySelector('#search-status').hidden = true;
}

function previewGreetingOptions() {
  greetingOptions.hidden = !greetingToggle.checked;
}

document.querySelector('#tune').addEventListener('click', () => {
  greetingToggle.checked = display.greeting !== false;
  searchToggle.checked = display.search === true;
  previewGreetingOptions();
});

greetingToggle.addEventListener('change', previewGreetingOptions);
document.querySelector('#save').addEventListener('click', () => {
  display = {greeting: greetingToggle.checked, search: searchToggle.checked};
  try {
    localStorage.setItem(displayKey, JSON.stringify(display));
  } catch {
    // The choices still apply to this tab when storage is unavailable.
  }
  applyDisplay();
});

window.addEventListener('storage', event => {
  if (event.key === displayKey || event.key === null) {
    display = readDisplay();
    applyDisplay();
  }
});

applyDisplay();
