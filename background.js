'use strict';

const pondUrl = chrome.runtime.getURL('index.html');

function isNewTab(url) {
  return (
    url === 'chrome://newtab/' ||
    url === 'dia://newtab/' ||
    url?.startsWith('chrome://start-page/') ||
    url?.startsWith('dia://start-page/')
  );
}

function showPond(tabId, url) {
  if (!isNewTab(url)) return;
  // The tab can be closed before Dia completes the navigation.
  chrome.tabs.update(tabId, {url: pondUrl}).catch(() => {});
}

chrome.tabs.onUpdated.addListener((tabId, change) => showPond(tabId, change.url));
chrome.tabs.onCreated.addListener(tab => showPond(tab.id, tab.pendingUrl || tab.url));

chrome.commands.onCommand.addListener(command => {
  if (command === 'open-koi') {
    // Creating a new tab without an explicit url lets Chromium/Dia keep focus in the top address bar
    // while chrome_url_overrides (or showPond) loads the koi pond.
    chrome.tabs.create({});
  }
});
