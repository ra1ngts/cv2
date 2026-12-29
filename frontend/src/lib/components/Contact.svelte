<script>
  import { stateCtx, contactForm } from '../../store.svelte';
  import { showToast } from '../../utils';

  const ordering = ['name', 'email', 'subject', 'message'];
  const isFormEmpty = $derived(ordering.every((key) => !stateCtx.contactsData[key]?.trim()));

  async function handleSend(event) {
    event.preventDefault();
    if (stateCtx.isSubmitting || isFormEmpty) return;

    stateCtx.formErrors = {};
    stateCtx.toast.show = false;

    const formEl = event.currentTarget;
    let hasClientErrors = false;

    for (const key of ordering) {
      const inputEl = formEl.elements[key];
      if (inputEl && !inputEl.checkValidity()) {
        stateCtx.formErrors[key] = inputEl.validationMessage;
        hasClientErrors = true;
      }
    }

    if (hasClientErrors) {
      return;
    }

    stateCtx.isSubmitting = true;
    const isRu = document.documentElement.lang?.toLowerCase().startsWith('ru');

    try {
      if (!window.grecaptcha) {
        showToast(
          isRu ? 'Капча заблокирована. Отключите блокировщик рекламы.' : 'reCAPTCHA blocked. Disable ad blocker.',
          'error',
        );
        return;
      }

      await new Promise((resolve) => window.grecaptcha.ready(resolve));
      const token = await window.grecaptcha.execute(window.RECAPTCHA_SITE_KEY, { action: 'submit' });

      const response = await fetch('', {
        method: 'POST',
        body: contactForm(token),
        headers: {
          Accept: 'application/json',
          'X-CSRFToken': document.cookie.match(/csrftoken=([^;]+)/)?.[1] ?? '',
          'X-Requested-With': 'XMLHttpRequest',
        },
      });

      const result = await response.json().catch(() => null);

      if (response.status === 400 && result?.errors) {
        const cleanedErrors = {};
        for (const [field, array] of Object.entries(result.errors)) {
          cleanedErrors[field] = array[0]?.message;
        }
        stateCtx.formErrors = cleanedErrors;

        if (cleanedErrors.captcha) {
          showToast(cleanedErrors.captcha, 'error');
        }
        return;
      }

      if (!response.ok || result?.status === 'error') {
        showToast(
          result?.message ||
            (isRu
              ? 'Не удалось отправить сообщение. Попробуйте позже.'
              : 'Failed to send message. Please try again later.'),
          'error',
        );
        return;
      }

      stateCtx.contactsData = { name: '', email: '', subject: '', message: '' };
      showToast(result?.message, 'success');
    } catch {
      showToast(
        isRu
          ? 'Не удалось отправить сообщение. Проверьте подключение к интернету.'
          : 'Failed to send message. Check your internet connection.',
        'error',
      );
    } finally {
      stateCtx.isSubmitting = false;
    }
  }
</script>

<form onsubmit={handleSend} novalidate class="max-w-md space-y-4">
  {#each ordering as orderItem}
    {#if stateCtx.form[orderItem]}
      {@const field = stateCtx.form[orderItem]}
      {@const errorMsg = stateCtx.formErrors[orderItem]}

      <div class="flex flex-col">
        {#if field.input_type === 'textarea'}
          <textarea
            id={orderItem}
            name={orderItem}
            bind:value={stateCtx.contactsData[orderItem]}
            oninput={() => (stateCtx.formErrors[orderItem] = '')}
            rows={field.rows || 4}
            placeholder={field.placeholder || field.label}
            required={field.required}
            minlength={field.min_length}
            maxlength={field.max_length}
            class="block w-full rounded-2xl border p-2.5 shadow-sm transition-all duration-300 outline-none {errorMsg
              ? 'border-red-500 focus:border-red-500 focus:ring-red-200/20'
              : 'border-gray-500 focus:border-cyan-200 focus:ring-cyan-200/10'}"></textarea>
        {:else}
          <input
            type={field.input_type}
            id={orderItem}
            name={orderItem}
            bind:value={stateCtx.contactsData[orderItem]}
            oninput={() => (stateCtx.formErrors[orderItem] = '')}
            placeholder={field.placeholder || field.label}
            required={field.required}
            minlength={field.min_length}
            maxlength={field.max_length}
            class="block w-full rounded-2xl border p-2.5 shadow-sm transition-all duration-300 outline-none {errorMsg
              ? 'border-red-500 focus:border-red-500 focus:ring-red-200/20'
              : 'border-gray-500 focus:border-cyan-200 focus:ring-cyan-200/10'}"
          />
        {/if}

        {#if errorMsg}
          <span class="mt-1 pl-3 text-sm text-red-400">
            {errorMsg}
          </span>
        {/if}
      </div>
    {/if}
  {/each}

  <button
    type="submit"
    disabled={stateCtx.isSubmitting || isFormEmpty}
    class="w-full rounded-2xl bg-cyan-400 px-4 py-3 text-base font-bold text-cyan-800 shadow-lg shadow-cyan-400/30 transition-colors duration-300 hover:cursor-pointer hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-50 disabled:shadow-none disabled:hover:bg-cyan-400"
  >
    {stateCtx.isSubmitting ? stateCtx.translation?.contact?.post?.sending : stateCtx.translation?.contact?.post?.submit}
  </button>
</form>
