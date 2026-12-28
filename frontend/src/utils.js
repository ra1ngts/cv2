import { stateCtx } from './store.svelte';

// formateDate
export function formateDate(date) {
  if (!date) return '...';

  const dateObj = new Date(date);

  if (isNaN(dateObj.getTime())) {
    return 'Date not found';
  }

  const isRu = document.documentElement.lang?.toLowerCase().startsWith('ru');

  if (isRu) {
    return dateObj.toLocaleDateString('ru-RU', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    });
  }

  return dateObj
    .toLocaleDateString('en-US', {
      month: '2-digit',
      year: 'numeric',
    })
    .replace('/', ' / ');
}

// getDuration
export function getDuration(startDate, endDate, isCurrent) {
  const start = formateDate(startDate);

  if (isCurrent || !endDate) {
    return `${start} — ${stateCtx.translation?.utils?.present ?? ''}`;
  }

  const end = formateDate(endDate);
  return `${start} — ${end}`;
}

// Email address validation
export function isEmailValidate(email) {
  const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
  return pattern.test(email);
}

let toastTimer;

// showToast
export function showToast(message, type = 'success') {
  clearTimeout(toastTimer);

  stateCtx.toast = {
    message,
    type,
    show: true,
  };

  if (type !== 'error') {
    toastTimer = setTimeout(() => {
      stateCtx.toast.show = false;
    }, 3000);
  }
}
