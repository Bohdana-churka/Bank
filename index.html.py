<!DOCTYPE html>
<html lang="uk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Банківський симулятор</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    html, body {
      width: 100%;
      height: 100%;
      background: #141924;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      font-family: Arial, sans-serif;
      touch-action: manipulation;
    }
    canvas {
      max-width: 100vw;
      max-height: 100vh;
      aspect-ratio: 1000 / 600;
      width: 100%;
      height: auto;
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5);
    }
  </style>
</head>
<body>
  <canvas id="game" width="1000" height="600"></canvas>

  <script>
    const canvas = document.getElementById("game");
    const ctx = canvas.getContext("2d");
    const W = 1000;
    const H = 600;

    const DEPOSITOR_PAYOUT = 1020;
    const BASE_REPAYMENT = 1100;
    const MAX_CLICK_PROFIT = 1100;
    const CLICK_STEP = 10;

    let state = createInitialState();
    let lastTime = performance.now();

    const bankRect = { x: 365, y: 65, w: 270, h: 155 };
    const buildingRect = { x: 685, y: 390, w: 230, h: 150 };
    const startBtn = { x: W / 2 - 110, y: H - 100, w: 220, h: 50 };
    const settleBtn = { x: 350, y: 475, w: 300, h: 52 };
    const restartBtn = { x: W / 2 - 100, y: 535, w: 200, h: 42 };

    function createInitialState() {
      return {
        stage: "intro",
        bankBalance: 0,
        clickProfit: 0,
        transferProgress: 0,
        payoutProgress: 0,
        buildingAppear: 0,
        buildingBounce: 0,
        popups: []
      };
    }

    function lerp(a, b, t) {
      return a + (b - a) * t;
    }

    function getRepaymentTotal() {
      return BASE_REPAYMENT + state.clickProfit;
    }

    function startPayout() {
      if (state.stage === "clicking") {
        state.payoutProgress = 0;
        state.stage = "payout";
      }
    }

    function finalizeSettlement() {
      state.bankBalance = BASE_REPAYMENT - DEPOSITOR_PAYOUT;
      state.stage = "settled";
    }

    function spawnPopup(x, y) {
      state.buildingBounce = 1;
      state.popups.push({ x, y: y - 20, vy: -42, alpha: 1, text: "+10$" });
    }

    function update(dt) {
      if (state.stage === "transfer") {
        state.transferProgress = Math.min(1, state.transferProgress + dt * 0.18);
        if (state.transferProgress >= 1) {
          state.stage = "clicking";
          state.buildingBounce = 1;
        }
      } else if (state.stage === "payout") {
        state.payoutProgress = Math.min(1, state.payoutProgress + dt * 0.15);
        if (state.payoutProgress >= 1) {
          finalizeSettlement();
        }
      }

      if (["clicking", "payout", "settled"].includes(state.stage)) {
        state.buildingAppear = Math.min(1, state.buildingAppear + dt * 1.8);
      }
      state.buildingBounce = Math.max(0, state.buildingBounce - dt * 3.2);

      state.popups = state.popups.filter(p => {
        p.y += p.vy * dt;
        p.alpha -= 0.55 * dt;
        return p.alpha > 0;
      });
    }

    function drawText(text, size, color, cx, cy, bold = false) {
      ctx.save();
      ctx.font = `${bold ? "bold " : ""}${size}px Arial, sans-serif`;
      ctx.fillStyle = color;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, cx, cy);
      ctx.restore();
    }

    function drawButton(rect, label, fill, border) {
      ctx.fillStyle = fill;
      ctx.strokeStyle = border;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(rect.x, rect.y, rect.w, rect.h, 10);
      ctx.fill();
      ctx.stroke();
      drawText(label, 21, "#f0f5ff", rect.x + rect.w / 2, rect.y + rect.h / 2);
    }

    function drawCharacter(cx, bottomY, role) {
      const isDep = role === "depositor";
      const hair = isDep ? "#242c3e" : "#44242c";
      const coat = isDep ? "#3666a8" : "#a83a48";
      const trim = isDep ? "#9bc3f0" : "#f5c86e";
      const pants = isDep ? "#243048" : "#2c222a";

      ctx.fillStyle = "#0c0f16";
      ctx.beginPath();
      ctx.ellipse(cx, bottomY, 34, 6, 0, 0, Math.PI * 2);
      ctx.fill();

      const legTop = bottomY - 44;
      ctx.fillStyle = pants;
      ctx.fillRect(cx - 17, legTop, 11, 36);
      ctx.fillRect(cx + 6, legTop, 11, 36);
      ctx.fillStyle = "#181820";
      ctx.fillRect(cx - 19, legTop + 32, 15, 8);
      ctx.fillRect(cx + 4, legTop + 32, 15, 8);

      ctx.fillStyle = coat;
      ctx.strokeStyle = trim;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(cx - 21, legTop - 42, 42, 46, 7);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = hair;
      ctx.beginPath();
      ctx.ellipse(cx, legTop - 66, 18, 17, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }

    function drawBill(cx, cy, label, scale = 1) {
      const w = Math.max(24, 92 * scale);
      const h = Math.max(12, 40 * scale);
      ctx.fillStyle = "#2e9b52";
      ctx.strokeStyle = "#96f5af";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(cx - w / 2, cy - h / 2, w, h, 5);
      ctx.fill();
      ctx.stroke();
      if (scale > 0.55) {
        drawText(label, 18, "#f5fff5", cx, cy, true);
      }
    }

    function drawBuilding() {
      if (state.buildingAppear <= 0) return;
      const canClick = state.stage === "clicking" && state.clickProfit < MAX_CLICK_PROFIT;
      const scale = state.buildingAppear * (1 + 0.07 * state.buildingBounce);
      const w = buildingRect.w * scale;
      const h = buildingRect.h * scale;
      const cx = buildingRect.x + buildingRect.w / 2;
      const cy = buildingRect.y + buildingRect.h / 2;

      ctx.fillStyle = canClick ? "#80662a" : "#48443c";
      ctx.strokeStyle = canClick ? "#f5cd55" : "#918c7d";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(cx - w / 2, cy - h / 2 + 24 * scale, w, h - 24 * scale, 8);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#9e5634";
      ctx.beginPath();
      ctx.moveTo(cx - w / 2 - 12 * scale, cy - h / 2 + 28 * scale);
      ctx.lineTo(cx, cy - h / 2 - 10 * scale);
      ctx.lineTo(cx + w / 2 + 12 * scale, cy - h / 2 + 28 * scale);
      ctx.closePath();
      ctx.fill();

      if (state.buildingAppear > 0.75) {
        drawText("ПРИБУТОК", 20, "#fff091", cx, cy - 8);
        drawText(`Наклацано: ${state.clickProfit}$ / ${MAX_CLICK_PROFIT}$`, 16, "#8cffaf", cx, cy + 18);
        drawText(canClick ? "+10$ за клік/дотик" : "Ліміт / Готово", 15, "#f0f5ff", cx, cy + h / 2 + 16);
      }
    }

    function render() {
      ctx.fillStyle = "#141924";
      ctx.fillRect(0, 0, W, H);

      if (state.stage === "intro") {
        ctx.fillStyle = "#1c2434";
        ctx.strokeStyle = "#5582c3";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(75, 55, W - 150, H - 110, 14);
        ctx.fill();
        ctx.stroke();

        drawText("БАНКІВСЬКИЙ СИМУЛЯТОР", 27, "#f0f5ff", W / 2, 100, true);
        drawText("Короткі правила гри", 21, "#a0cdf5", W / 2, 145);

        const lines = [
          "1. Вкладник вносить 1000$ у банк під 2% і має отримати 1020$.",
          "2. Банк передає 1000$ позичальнику для створення бізнесу.",
          "3. Позичальник має повернути 1100$ — кредит із 10% надбавкою.",
          "4. Натискай по будівлі: кожен клік/дотик приносить 10$, максимум 1100$.",
          "5. Після погашення вкладник отримує 1020$, банк — 80$."
        ];
        ctx.font = "16px Arial, sans-serif";
        ctx.fillStyle = "#dce6f5";
        ctx.textAlign = "left";
        lines.forEach((line, i) => ctx.fillText(line, 110, 200 + i * 40));

        drawButton(startBtn, "Почати гру", "#37875f", "#91ebb4");
        return;
      }

      drawText("БАНКІВСЬКИЙ СИМУЛЯТОР", 27, "#f0f5ff", 190, 30, true);

      ctx.fillStyle = "#20443a";
      ctx.strokeStyle = "#5ad296";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(bankRect.x, bankRect.y, bankRect.w, bankRect.h, 12);
      ctx.fill();
      ctx.stroke();

      drawText("БАНК", 27, "#82f5b4", bankRect.x + bankRect.w / 2, bankRect.y + 30, true);
      drawText(`Рахунок: ${state.bankBalance}$`, 21, "#ffe16e", bankRect.x + bankRect.w / 2, bankRect.y + 72);
      drawText(`До виплати вкладнику: ${DEPOSITOR_PAYOUT}$`, 16, "#c3e6d2", bankRect.x + bankRect.w / 2, bankRect.y + 112);

      drawCharacter(120, 295, "depositor");
      drawCharacter(815, 295, "borrower");
      drawText("Вкладник", 16, "#91cdff", 120, 320);
      drawText("Позичальник", 16, "#ffb99b", 815, 320);
      drawText("Вкладає 1000$", 16, "#91cdff", 120, 342);
      drawText(`Повертає: ${getRepaymentTotal()}$`, 16, "#ffb99b", 815, 342);

      const spread = BASE_REPAYMENT - DEPOSITOR_PAYOUT;
      if (state.stage === "transfer") {
        const p = state.transferProgress;
        if (p < 0.4) {
          drawBill(lerp(120, 500, p / 0.4), 125, "1000$");
        } else if (p < 0.8) {
          drawBill(lerp(500, 815, (p - 0.4) / 0.4), 125, "1000$");
        } else {
          const t = (p - 0.8) / 0.2;
          drawBill(
            lerp(815, buildingRect.x + buildingRect.w / 2, t),
            lerp(155, buildingRect.y + buildingRect.h / 2, t),
            "1000$",
            Math.max(0.3, 1 - 0.6 * t)
          );
        }
        drawText("Передача 1000$ через банк у бізнес...", 16, "#becde1", W / 2, 365);
      } else if (state.stage === "payout") {
        const p = state.payoutProgress;
        if (p < 0.45) {
          drawBill(lerp(815, 500, p / 0.45), 125, `${getRepaymentTotal()}$`);
          drawText(`Погашення кредиту: ${getRepaymentTotal()}$ надходить у банк...`, 16, "#bef0d7", W / 2, 365);
        } else {
          const t = (p - 0.45) / 0.55;
          drawBill(lerp(500, 120, t), 125, `${DEPOSITOR_PAYOUT}$`);
          drawBill(500, lerp(bankRect.y + bankRect.h + 20, bankRect.y + bankRect.h + 70, t), `${spread}$`);
          drawText(`Банк виплачує ${DEPOSITOR_PAYOUT}$ вкладнику та залишає собі ${spread}$. Кліки: ${state.clickProfit}$`, 16, "#bef0d7", W / 2, 365);
        }
      }

      drawBuilding();

      state.popups.forEach(p => {
        ctx.save();
        ctx.globalAlpha = Math.max(0, Math.min(1, p.alpha));
        drawText(p.text, 20, "#82f5b4", p.x, p.y, true);
        ctx.restore();
      });

      if (state.stage === "clicking") {
        drawButton(settleBtn, "Погасити кредит", "#3773b9", "#8cc3ff");
        drawText("Натискай на будівлю, щоб заробити до 1100$", 16, "#becde1", W / 2, 555);
      } else if (state.stage === "settled") {
        ctx.fillStyle = "#1c322b";
        ctx.strokeStyle = "#5ad296";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(105, 455, 790, 105, 12);
        ctx.fill();
        ctx.stroke();

        drawText("ЦИКЛ ЗАВЕРШЕНО!", 27, "#82f5b4", W / 2, 478, true);
        drawText(`Вкладнику: ${DEPOSITOR_PAYOUT}$`, 16, "#f0f5ff", 260, 520);
        drawText(`Банк заробив: ${state.bankBalance}$`, 16, "#ffe16e", 500, 520);
        drawButton(restartBtn, "Новий цикл", "#468c5f", "#96f0b4");
      }
    }

    function inside(pt, rect) {
      return pt.x >= rect.x && pt.x <= rect.x + rect.w && pt.y >= rect.y && pt.y <= rect.y + rect.h;
    }

    function toCanvasCoords(clientX, clientY) {
      const r = canvas.getBoundingClientRect();
      return {
        x: ((clientX - r.left) / r.width) * W,
        y: ((clientY - r.top) / r.height) * H
      };
    }

    function handlePress(pt) {
      if (state.stage === "intro") {
        if (inside(pt, startBtn)) state.stage = "transfer";
      } else if (state.stage === "clicking") {
        if (inside(pt, buildingRect) && state.clickProfit < MAX_CLICK_PROFIT) {
          state.clickProfit = Math.min(MAX_CLICK_PROFIT, state.clickProfit + CLICK_STEP);
          spawnPopup(pt.x, pt.y);
        } else if (inside(pt, settleBtn)) {
          startPayout();
        }
      } else if (state.stage === "settled") {
        if (inside(pt, restartBtn)) {
          state = createInitialState();
          state.stage = "transfer";
        }
      }
    }

    canvas.addEventListener("pointerdown", e => handlePress(toCanvasCoords(e.clientX, e.clientY)));
    window.addEventListener("keydown", e => {
      if (state.stage === "intro" && (e.code === "Space" || e.code === "Enter")) {
        state.stage = "transfer";
      } else if (state.stage === "settled" && e.code === "Space") {
        state = createInitialState();
        state.stage = "transfer";
      }
    });

    function loop(now) {
      const dt = Math.min((now - lastTime) / 1000, 0.05);
      lastTime = now;
      update(dt);
      render();
      requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);
  </script>
</body>
</html>