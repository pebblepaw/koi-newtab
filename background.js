'use strict';

const pondUrl = chrome.runtime.getURL('index.html');

function showPond(tabId, url) {
  if (url !== 'chrome://newtab/' && !url?.startsWith('chrome://start-page/')) return;
  // The tab can be closed before Dia completes the navigation.
  chrome.tabs.update(tabId, {url: pondUrl}).catch(() => {});
}

chrome.tabs.onUpdated.addListener((tabId, change) => showPond(tabId, change.url));
chrome.tabs.onCreated.addListener(tab => showPond(tab.id, tab.pendingUrl || tab.url));

chrome.commands.onCommand.addListener(command => {
  if (command === 'open-koi') {
    chrome.tabs.create({url: pondUrl});
  }
});
