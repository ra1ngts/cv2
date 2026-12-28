<script>
  import { stateCtx } from '../../store.svelte';
  import { fade, fly } from 'svelte/transition';

  const toastStyles = {
    success: 'text-cyan-800 bg-cyan-400',
    error: 'text-red-800 bg-red-400',
  };
</script>

{#if stateCtx.toast?.show}
  <div
    in:fly={{ y: 50, duration: 300 }}
    out:fade
    class="fixed bottom-10 left-1/2 z-50 mb-8 flex w-[90vw] max-w-md -translate-x-1/2 items-center justify-between gap-2 rounded-2xl p-3 shadow-2xl transition-all {toastStyles[
      stateCtx.toast?.type
    ] || toastStyles.success}"
  >
    <div class="text-base font-bold whitespace-pre-line">
      {stateCtx.toast.message}
    </div>

    <button
      onclick={() => (stateCtx.toast.show = false)}
      aria-label="Close"
      class="ml-4 cursor-pointer transition-opacity hover:opacity-70"
    >
      ✕
    </button>
  </div>
{/if}
