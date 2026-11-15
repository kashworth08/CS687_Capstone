// Login Page for all users

function LoginPage({onLogin}) {
    return(
        <main className = "app">
            <header className = "app-header">
                <h1>
                    HR Policy Acknowledgment Portal
                </h1>
                <p>
                    Centralized workspace for tracking and acknowledging updated policies.
                </p>
            </header>

            <section className = "welcome">
                <h2>
                    Welcome!
                </h2>
                <p>
                    Sign in to access your account.
                </p>
                <button onClick = {onLogin}>
                    Sign in with Microsoft
                </button>
            </section>
        </main>
    );
}

export default LoginPage;