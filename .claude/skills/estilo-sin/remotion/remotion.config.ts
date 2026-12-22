import { Config } from "@remotion/cli/config";
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(100);
Config.setConcurrency(4);
// Cloud container: use the preinstalled Chromium instead of downloading one
Config.setBrowserExecutable(process.env.REMOTION_CHROME ?? "/opt/pw-browsers/chromium_headless_shell");
Config.setCrf(14);
