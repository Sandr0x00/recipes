/**
 * Keeps the screen on (no standby) while a recipe is open, using the Screen Wake Lock API.
 *
 * - The browser releases the lock whenever the tab is hidden; it is requested again
 *   when the page becomes visible.
 * - Some browsers only grant it after a user interaction, so a failed request is
 *   retried on the next tap/click.
 * - Does nothing in browsers without support.
 *
 * Returns a function that releases the lock and removes all listeners.
 */
export function keepScreenOn(): () => void {
	if (!('wakeLock' in navigator)) {
		return () => {};
	}

	let lock: WakeLockSentinel | null = null;
	let stopped = false;

	async function acquire() {
		if (stopped || lock || document.visibilityState !== 'visible') {
			return;
		}
		try {
			lock = await navigator.wakeLock.request('screen');
			lock.addEventListener('release', () => {
				lock = null;
			});
			if (stopped) {
				// stopped while the request was pending
				await lock.release();
			}
		} catch {
			// not allowed (yet), e.g. no user interaction or battery saver: retry on next tap
			document.addEventListener('pointerdown', acquire, { once: true });
		}
	}

	document.addEventListener('visibilitychange', acquire);
	acquire();

	return () => {
		stopped = true;
		document.removeEventListener('visibilitychange', acquire);
		document.removeEventListener('pointerdown', acquire);
		lock?.release();
		lock = null;
	};
}
