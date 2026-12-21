'use strict';

const searchForm = document.querySelector('#search');
const searchStatus = document.querySelector('#search-status');

searchForm.addEventListener('submit', async event => {
  event.preventDefault();
  const text = searchForm.elements.q.value.trim();
  if (!text) return;

  searchStatus.hidden = true;
  try {
    await chrome.search.query({text, disposition: 'CURRENT_TAB'});
  } catch {
    searchStatus.textContent = 'Search is unavailable here. Use your browser’s address bar to search.';
    searchStatus.hidden = false;
  }
});
