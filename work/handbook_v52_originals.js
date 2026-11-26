const originalsPack = /* ORIGINALS_INDEX */ {};
let originalsFile;

async function artworkBlob(filename, embeddedSource) {
  if (!Object.hasOwn(originalsPack.entries, filename)) {
    return (await fetch(embeddedSource)).blob();
  }

  if (!originalsFile) {
    const dialog = document.querySelector('#originals-dialog');
    const input = dialog.querySelector('input');
    const status = dialog.querySelector('#originals-status');
    input.value = '';
    status.textContent = '';
    const selected = await new Promise(resolve => {
      const controller = new AbortController();
      const options = {signal: controller.signal};
      dialog.addEventListener('close', () => {
        controller.abort();
        resolve(originalsFile);
      }, {once: true});
      input.addEventListener('change', async () => {
        const file = input.files[0];
        if (!file) return;
        const signature = await file.slice(-originalsPack.signature.length).text();
        if (file.size !== originalsPack.bytes || signature !== originalsPack.signature) {
          status.textContent = '请选择与这份手册配套的原图 ZIP。';
          input.value = '';
          return;
        }
        originalsFile = file;
        dialog.close();
      }, options);
      dialog.showModal();
    });
    if (!selected) return null;
  }

  const [offset, length] = originalsPack.entries[filename];
  const type = filename.endsWith('.png') ? 'image/png' : 'image/svg+xml';
  return originalsFile.slice(offset, offset + length, type);
}
