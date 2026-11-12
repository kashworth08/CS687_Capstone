import {useMsal, useIsAuthenticated} from "@azure/msal-react";
import {loginRequest} from "./authConfig";

function App() {
  const {instance} = useMsal();
  const isAuthenticated = useIsAuthenticated();

  const handleLogin = () => {
    instance.loginRedirect(loginRequest);
  };

  const handleLogout = () => {
    instance.logoutRedirect();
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
              Welcome
            </h2>
            <p>
              You are successfully signed in with Microsoft.
            </p>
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