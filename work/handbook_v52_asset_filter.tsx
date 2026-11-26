import { useEffect, useState } from 'react';
import { flushSync } from 'react-dom';
import { createRoot } from 'react-dom/client';
import { Dropdown } from '../../aisee design systerm/src/components/Dropdown';
import { Toggle } from '../../aisee design systerm/src/components/Toggle';

function AssetFilter({ field, mount }: { field: HTMLSelectElement; mount: HTMLElement }) {
  const [value, setValue] = useState(field.value);
  const isColour = field.id === 'asset-colour';
  const [items] = useState(() => Array.from(field.options, option => ({
    id: option.value,
    label: option.text,
    leading: isColour && option.value !== 'all'
      ? <span className="asset-colour-swatch" style={{ backgroundColor: option.value }} />
      : undefined,
  })));

  useEffect(() => {
    field.hidden = true;
    mount.hidden = false;
    const syncValue = () => setValue(field.value);
    field.addEventListener('change', syncValue);
    return () => field.removeEventListener('change', syncValue);
  }, [field, mount]);

  return <Dropdown items={items}
    value={isColour && value === 'all' ? '' : value}
    placeholder={isColour ? '颜色筛选' : undefined}
    ariaLabel={isColour ? '颜色筛选' : '筛选文件格式'} onValueChange={next => {
    field.value = next;
    field.dispatchEvent(new Event('change', { bubbles: true }));
    mount.querySelector<HTMLButtonElement>('.aisee-dropdown__trigger')?.focus();
  }} />;
}

// The inline controllers bind to the native inputs after this bundle.
flushSync(() => {
  for (const [fieldId, mountId] of [['category', 'asset-category'], ['asset-colour', 'asset-colour-menu']]) {
    const field = document.querySelector<HTMLSelectElement>(`#${fieldId}`)!;
    const mount = document.querySelector<HTMLElement>(`#${mountId}`)!;
    createRoot(mount).render(<AssetFilter field={field} mount={mount} />);
  }
  createRoot(document.querySelector('#asset-motion-toggle')!).render(
    <Toggle label="动作预览" aria-label="动作预览" color="lime" size={16} />,
  );
  for (const host of document.querySelectorAll('.book-sound-toggle')) {
    createRoot(host).render(<Toggle label="声音" aria-label="交互声音" color="lime" size={16} />);
  }
});
