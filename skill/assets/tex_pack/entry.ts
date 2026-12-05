// export every texture of the pack to PNG (export.mjs bundles this, headless Chrome runs it, the DOM holds the PNGs)
import * as E from "../../../../cartoon-short/src/engine/paint";
import * as N from "./painters";
const T: [string, () => any][] = [
  ["planksHD", () => E.planksHD()], ["beamHD", () => E.beamHD()],
  ["stoneHD", () => E.stoneHD("stoneHD")], ["towerHD", () => E.stoneHD("towerHD")], ["tstoneHD", () => E.stoneHD("tstoneHD")], ["wallHD", () => E.stoneHD("wallHD")], ["copeHD", () => E.stoneHD("copeHD")],
  ["cobbleHD", () => E.cobbleHD()], ["roofHD_tile", () => E.roofHD("#a8543a")], ["roofHD_slate", () => E.roofHD("#5b6472", true)], ["grassHD", () => E.grassHD()],
  ["asphaltHD", () => E.asphaltHD()], ["concreteHD", () => E.concreteHD()], ["tileHD", () => E.tileHD()], ["carpetHD", () => E.carpetHD()], ["rugHD", () => E.rugHD()],
  ["metalHD", () => E.metalHD()], ["metalHD_blued", () => E.metalHD("metalHD_blued", "#3e4552")], ["metalHD_olive", () => E.metalHD("metalHD_olive", "#5f6a44")], ["plasterHD", () => E.plasterHD()],
  ["cloudHD_day", () => E.cloudHD(3)], ["cloudHD_gold", () => E.cloudHD(5, E.CLOUD_GOLD)], ["chainHD", () => E.chainHD()],
  ["dirtHD", () => N.dirtHD()], ["mudHD", () => N.mudHD()], ["sandHD", () => N.sandHD()], ["gravelHD", () => N.gravelHD()], ["rockHD", () => N.rockHD()], ["snowHD", () => N.snowHD()], ["meadowHD", () => N.meadowHD()],
  ["brickHD", () => N.brickHD()], ["brickOldHD", () => N.brickHD("brickOldHD", "#a24e36", "#4e3226", true)], ["sandbagHD", () => N.sandbagHD()], ["logsHD", () => N.logsHD()], ["barkHD", () => N.barkHD()],
  ["boardsHD", () => N.boardsHD()], ["boardsHD_grey", () => N.boardsHD("boardsHD_grey", "#8c8577")], ["crateHD", () => N.crateHD()], ["duckboardHD", () => N.duckboardHD()],
  ["rivetHD", () => N.rivetHD()], ["rustHD", () => N.rustHD()], ["corrugHD", () => N.corrugHD()], ["brassHD", () => N.brassHD()],
  ["canvasHD", () => N.canvasHD()], ["leatherHD", () => N.leatherHD()], ["strawHD", () => N.strawHD()], ["thatchHD", () => N.thatchHD()], ["logEndHD", () => N.logEndHD()], ["timberHD", () => N.timberHD()], ["timberHD_dark", () => N.timberHD("timberHD_dark", "#6e4428")],
];
const out: Record<string, string> = {};
for (const [k, f] of T) { try { const t = f(); out[k] = (t.image as HTMLCanvasElement).toDataURL("image/png"); } catch (e) { out[k] = "ERR " + e; } }
const pre = document.createElement("pre"); pre.id = "out"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
