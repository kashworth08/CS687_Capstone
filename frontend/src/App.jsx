import {useMsal, useIsAuthenticated} from "@azure/msal-react";
import {loginRequest} from "./authConfig";
import {useState, useEffect} from "react";

import {BrowserRouter, Routes, Route, Navigate} from "react-router-dom";
import LoginPage from "./pages/LoginPage";
import HRDashboard from "./pages/HRDashboard";
import EmployeeDashboard from "./pages/EmployeeDashboard";
import ManagerDashboard from "./pages/ManagerDashboard";
import "./App.css";

const apiRequest = {
  scopes: [
    "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"
  ],
};

function getDashboardPath(role) {
  if (role === "HR Administrator" || role === "HR Representative") {
    return "/hr-dashboard";
  } else if (role === "Business Manager") {
    return "/manager-dashboard";
  } else if (role === "Employee"){
    return "/employee-dashboard";
  } else{
    return "/"
  }
}

function App() {
  const {instance, accounts} = useMsal();
  const account = accounts[0];

  const tokenRequest = {
    ...apiRequest,
    account:account
  };

  const getApiToken = async() => {
    const response = await instance.acquireTokenSilent(tokenRequest);
    return response.accessToken;
  };

  window.getApiToken = getApiToken; 

  const isAuthenticated = useIsAuthenticated();
  const [backendMessage, setBackendMessage] = useState("");

  const[profile,setProfile] = useState(null);

  const[isLoading,setIsLoading] = useState(true);

  useEffect(() => {
    const loadProfile = async () => {
      if (!isAuthenticated || !account) {
        setProfile(null);
        setIsLoading(false);
        return;
      }

      try {
        setIsLoading(true);

        const tokenResponse = await instance.acquireTokenSilent({
          scopes: apiRequest.scopes,
          account: account
        });

        const response = await fetch(
          "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/me",
          {
            headers: {
              Authorization: `Bearer ${tokenResponse.accessToken}`
            }
          }
        );

        const profileData = await response.json();

        if (!response.ok) {
          throw new Error(profileData.detail || "Profile lookup failed.");
        }

        setProfile(profileData);
      } catch (error) {
        console.error("Profile loading error:", error);
        setBackendMessage(`Error: ${error.message}`);
      } finally {
        setIsLoading(false);
      }
    };

    loadProfile();
  }, [isAuthenticated, instance, account]);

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

    console.log("/protected status:", response.status);

    const profileResponse = await fetch(
      "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/me",
      {
        headers: {
          Authorization: `Bearer ${tokenResponse.accessToken}`,
        },
      }
    );

    console.log("/me status:", profileResponse.status);

    const profileData = await profileResponse.json();

    if (!profileResponse.ok) {
      throw new Error(profileData.detail || "Profile lookup failed.");
    }

    setProfile(profileData)

    console.log("My Profile:", profileData);

    setBackendMessage(
      `Profile loaded! ${profileData.first_name} ${profileData.last_name} | Role: ${profile.role}`
    );
    if (profileData.role === "HR Administrator"){
      const hrResponse = await fetch(
      "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/hr-representatives",
     {
      headers: {
        Authorization: `Bearer ${tokenResponse.accessToken}`,
      },
     }
    );

    console.log("/hr-representatives status:", hrResponse.status);

    const representatives = await hrResponse.json();

    if (!hrResponse.ok) {
      throw new Error(representatives.detail || "HR Representative lookup failed.");
    }

    console.log("HR Representatives:", representatives);
    }
    if (profile.role === "HR Administrator" || profile.role === "HR Representative") {
      const companyResponse = await fetch(
      "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/companies",
     {
      headers: {
        Authorization: `Bearer ${tokenResponse.accessToken}`,
      },
     }
    );

    console.log("/companies stauts:", companyResponse.status);

    const companies = await companyResponse.json();

    if (!companyResponse.ok) {
      throw new Error(companies.detail || "Company lookup failed.");
    }

    console.log("Companies:", companies);
    }

    if (profile.role === "Business Manager") {
      const myCompanyResponse = await fetch(
      "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-company",
      {
        headers: {
          Authorization: `Bearer ${tokenResponse.accessToken}`,
        },
      }
    );

      console.log("/my-company status:", myCompanyResponse.status);

      const myCompany = await myCompanyResponse.json();

      console.log("My Company:", myCompany);

      const employeeResponse = await fetch(
      "https://redesigned-telegram-v6grgpw5vp9x2xxwq-8000.app.github.dev/my-company/employees",
      {
        headers: {
          Authorization: `Bearer ${tokenResponse.accessToken}`,
        },
      }
    );
      console.log("/my-company/employees status:", employeeResponse.status);
    
      const employees = await employeeResponse.json();

      console.log("Company Employees:", employees)
    }

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Backend authentication failed.");
    }

    setBackendMessage(
      `Profile loaded! ${profile.first_name} ${profile.last_name} | Role: ${profile.role}`
    );

  } catch (error) {
    console.error("Backend test error:", error);
    setBackendMessage(`Error: ${error.message}`);
  }
};

const dashboardPath = getDashboardPath(profile?.role);

  return (
    <BrowserRouter>
      <Routes>
        <Route path = "/" element = {
          isAuthenticated ? (
            isLoading ? (
              <p>Loading your profile...</p>
            ) : profile ? (
              <Navigate to = {dashboardPath} replace />
            ) : (
              <LoginPage onLogin = {handleLogin} />
            )
          ) : (
            <LoginPage onLogin = {handleLogin} />
          )
        }
      />

      <Route path = "/hr-dashboard" element = {
        isAuthenticated && profile ? (
          profile.role === "HR Administrator" || profile.role === "HR Representative" ? (
            <HRDashboard/>
          ) : (
            <Navigate to = {dashboardPath} replace/>
          )
        ) : (
          <Navigate to = "/" replace/>
          )
        }
      />

      <Route path = "/manager-dashboard" element = {
        isAuthenticated && profile?.role === "Business Manager" ? (
            <ManagerDashboard/>
          ) : (
          <Navigate to = "/" replace/>
          )
        }
      />

      <Route path = "/employee-dashboard" element = {
        isAuthenticated && profile?.role === "Employee" ? (
            <EmployeeDashboard/>
          ) : (
          <Navigate to = "/" replace/>
          )
        }
      />
      
      <Route path = "*" element = {
        <Navigate to = "/" replace/>
        }
      />

      </Routes>
    </BrowserRouter>
  );

}

export default App