/* marcelbialas.dev — motyw + formularz kontaktowy */
{
	// ===== USTAWIENIA =====
	// Klucz z https://web3forms.com (wpisz tam swój e-mail → klucz przyjdzie mailem).
	// Klucz jest publiczny z założenia – można go trzymać w kodzie strony.
	// Dopóki jest pusty, formularz otwiera program pocztowy z gotową wiadomością.
	const WEB3FORMS_KEY = "7dfccce2-3b80-4524-8f1e-39182c7c27a8";
	const EMAIL = "marcelbialas.dev@gmail.com";
	const MIN_SECONDS = 4; // boty wysyłają formularz natychmiast
	const COOLDOWN_MINUTES = 2; // jedna wiadomość na 2 minuty z tej przeglądarki

	// ===== MOTYW =====
	const root = document.documentElement;
	const media = window.matchMedia("(prefers-color-scheme: dark)");
	const saved = () => {
		try {
			return localStorage.getItem("theme");
		} catch {
			return null;
		}
	};
	const apply = (t) => {
		root.dataset.theme = t;
	};
	media.addEventListener?.("change", (e) => {
		if (!saved()) apply(e.matches ? "dark" : "light");
	});
	document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
		btn.addEventListener("click", () => {
			const next = root.dataset.theme === "dark" ? "light" : "dark";
			apply(next);
			try {
				localStorage.setItem("theme", next);
			} catch {}
		});
	});

	// ===== ROK W STOPCE =====
	document.querySelectorAll("[data-year]").forEach((el) => {
		el.textContent = new Date().getFullYear();
	});

	// ===== FORMULARZ =====
	const form = document.getElementById("contact-form");
	if (form) {
		const started = Date.now();
		const status = form.querySelector(".status");
		const button = form.querySelector("button[type=submit]");
		const en = document.documentElement.lang === "en";
		const T = en
			? {
					sent: "Thanks! Your message has been sent.",
					wait: "One moment… try again in a few seconds.",
					fill: "Please fill in your name, email and message (min. 10 characters).",
					email: "Check your email address – it doesn't look right.",
					links: "Your message has too many links. Please remove some.",
					mailto: `Opening your email app… If nothing happens, email ${EMAIL} directly.`,
					cooldown: "Your message has already been sent. You can send another one shortly.",
					captcha: "Please tick “I am human”.",
					sending: "Sending…",
					ok: "Thanks! Your message arrived – I'll reply as soon as I can.",
					fail: (m) => `Couldn't send (${m}). Please email ${EMAIL} directly.`,
					subject: "Message",
				}
			: {
					sent: "Dziękuję! Wiadomość została wysłana.",
					wait: "Chwileczkę… spróbuj ponownie za kilka sekund.",
					fill: "Uzupełnij imię, e-mail i wiadomość (min. 10 znaków).",
					email: "Sprawdź adres e-mail – wygląda na niepoprawny.",
					links: "Wiadomość zawiera zbyt wiele linków. Usuń część z nich.",
					mailto: `Otwieram program pocztowy… Jeśli nic się nie stało, napisz bezpośrednio na ${EMAIL}.`,
					cooldown: "Wiadomość została już wysłana. Następną możesz wysłać za chwilę.",
					captcha: "Zaznacz „Nie jestem robotem”.",
					sending: "Wysyłanie…",
					ok: "Dziękuję! Wiadomość dotarła – odpowiem najszybciej, jak się da.",
					fail: (m) => `Nie udało się wysłać (${m}). Napisz bezpośrednio na ${EMAIL}.`,
					subject: "Wiadomość",
				};
		const show = (text, kind) => {
			status.hidden = false;
			status.textContent = text;
			status.className = "status " + (kind || "");
		};

		// hCaptcha (darmowe w Web3Forms) – tylko gdy formularz jest podłączony
		if (WEB3FORMS_KEY) {
			const s = document.createElement("script");
			s.src = "https://web3forms.com/client/script.js";
			s.async = true;
			s.defer = true;
			document.head.appendChild(s);
		} else {
			form.querySelector(".h-captcha")?.remove();
		}

		form.addEventListener("submit", async (e) => {
			e.preventDefault();
			const data = Object.fromEntries(new FormData(form));

			// pułapki na boty: ukryte pole + zbyt szybkie wysłanie
			if (data.botcheck || data.website) {
				show(T.sent, "ok");
				form.reset();
				return;
			}
			if ((Date.now() - started) / 1000 < MIN_SECONDS) {
				show(T.wait, "err");
				return;
			}

			if (
				!data.name?.trim() ||
				!data.email?.trim() ||
				(data.message || "").trim().length < 10
			) {
				show(T.fill, "err");
				return;
			}
			if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(data.email.trim())) {
				show(T.email, "err");
				return;
			}
			if ((data.message.match(/https?:\/\//g) || []).length > 3) {
				show(T.links, "err");
				return;
			}

			const topic = data.project ? `[${data.project}] ` : "";
			const subject = `${topic}${data.topic || T.subject} – ${data.name.trim()}`;

			// bez klucza: otwórz program pocztowy
			if (!WEB3FORMS_KEY) {
				const body = `${data.message.trim()}\n\n—\n${data.name.trim()} <${data.email.trim()}>`;
				window.location.href = `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
				show(T.mailto, "");
				return;
			}

			try {
				const last = Number(localStorage.getItem("contact_last") || 0);
				if (Date.now() - last < COOLDOWN_MINUTES * 60000) {
					show(T.cooldown, "err");
					return;
				}
			} catch {}

			const captcha = form.querySelector('[name="h-captcha-response"]');
			if (captcha && !captcha.value) {
				show(T.captcha, "err");
				return;
			}

			button.disabled = true;
			show(T.sending, "");
			try {
				const res = await fetch("https://api.web3forms.com/submit", {
					method: "POST",
					headers: {
						"Content-Type": "application/json",
						Accept: "application/json",
					},
					body: JSON.stringify({
						access_key: WEB3FORMS_KEY,
						subject,
						from_name: "marcelbialas.dev",
						name: data.name.trim(),
						email: data.email.trim(),
						replyto: data.email.trim(),
						project: data.project || "Ogólne",
						topic: data.topic || "",
						message: data.message.trim(),
						botcheck: "",
						"h-captcha-response": captcha?.value,
					}),
				});
				const json = await res.json();
				if (!res.ok || !json.success)
					throw new Error(json.message || res.status);
				show(T.ok, "ok");
				form.reset();
				try {
					localStorage.setItem("contact_last", String(Date.now()));
				} catch {}
				window.hcaptcha?.reset?.();
			} catch (err) {
				show(T.fail(err.message), "err");
			} finally {
				button.disabled = false;
			}
		});
	}
}
