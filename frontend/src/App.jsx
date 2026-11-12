import {useMsal, useIsAuthenticated} from "@azure/msal-react";
import {loginRequest} from "./authConfig";
import {useState} from "react";

const apiRequest = {
  scopes: [
    "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
  ],
};

function App() {
  const {instance, accounts} = useMsal();
  const isAuthenticated = useIsAuthenticated();
  const [backendMessage, setBackendMessage] = useState("");

  const handleLogin = () => {
    instance.loginRedirect(loginRequest);
  };

  const handleLogout = () => {
    instance.logoutRedirect();
  };

  const testBackend = async () => {
  try {
    setBackendMessage("Step 1: Requesting Microsoft token...");

    const tokenResponse = await instance.acquireTokenSilent({
      scopes: apiRequest.scopes,
      account: accounts[0],
    });

    setBackendMessage("Step 2: Microsoft token acquired!");

    const response = await fetch(
      "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/protected",
      {
        headers: {
          Authorization: `Bearer ${tokenResponse.accessToken}`,
        },
      }
    );

    setBackendMessage("Step 3: Backend responded!");

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Backend authentication failed.");
    }

    setBackendMessage(
      `${data.message} Role: ${data.role}`
    );

  } catch (error) {
    console.error("Backend test error:", error);
    setBackendMessage(`Error: ${error.message}`);
  }
};

  return (
    <main className = "app">
      <header className = "app-header">
        <h1>
          HR Management Portal
        </h1>
        <p>
          Your centralized workspace for managing client companies and employees.
        </p>
      </header>

      <section className = "welcome">
        {isAuthenticated ? (
          <>
            <h2>
              Welcome, {accounts[0]?.name || "User"}!
            </h2>
            <p>
              Email: {accounts[0]?.username}
            </p>
            <p>
              You are successfully signed in with Microsoft.
            </p>
            <button onClick = {testBackend}>
              Test Backend Connection
            </button>
            {backendMessage && <p>{backendMessage}</p>}
            <button onClick = {handleLogout}>
              Sign Out
            </button>
          </>
        ) : (
          <>
            <h2>
              Welcome
            </h2>
            <p>
              Sign in to access your HR management workspace.
            </p>
            <button onClick = {handleLogin}>
              Sign in with Microsoft
            </button>
          </>
        )}
      </section>
    </main>
  );
}

export default App