import React from "react";
import ReactDOM from "react-dom/client";
import {PublicClientApplication} from "@azure/msal-browser";
import {MsalProvider} from "@azure/msal-react";

import App from "./App.jsx"
import {msalConfig} from "./authConfig.js";
import "./index.css";

const msalInstance = new PublicClientApplication(msalConfig);

async function initializeApp() {
  await msalInstance.initialize();

  ReactDOM.createRoot(document.getElementById("root")).render(
    <React.StrictMode>
      <MsalProvider instance = {msalInstance}>
        <App />
      </MsalProvider>
    </React.StrictMode>
  );
}

initializeApp()