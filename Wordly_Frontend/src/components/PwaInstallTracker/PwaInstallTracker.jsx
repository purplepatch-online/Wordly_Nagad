import { useEffect } from "react";
import { activityLogSubmission, analyticEvent } from "../../helper";

// Tracks the browser's native PWA install flow (no custom UI).
// `beforeinstallprompt` = install available (do NOT preventDefault, keep native UI).
// `appinstalled` = install completed (fires for all install paths, iOS excluded).
export default function PwaInstallTracker() {
  useEffect(() => {
    const handleBeforeInstallPrompt = () => {
      // Let the browser keep its native install UI (no preventDefault).
      // Log once per session.
      if (sessionStorage.getItem("pwa_install_available_logged")) return;
      sessionStorage.setItem("pwa_install_available_logged", "1");

      activityLogSubmission("pwa_install_available");
      analyticEvent("pwa-install", "install-available");
    };

    const handleAppInstalled = () => {
      // Count the install once per device.
      if (localStorage.getItem("pwa_install_success_logged")) return;
      localStorage.setItem("pwa_install_success_logged", "1");

      activityLogSubmission("pwa_install_success");
      analyticEvent("pwa-install", "install-success");
    };

    window.addEventListener("beforeinstallprompt", handleBeforeInstallPrompt);
    window.addEventListener("appinstalled", handleAppInstalled);

    return () => {
      window.removeEventListener("beforeinstallprompt", handleBeforeInstallPrompt);
      window.removeEventListener("appinstalled", handleAppInstalled);
    };
  }, []);

  return null;
}
