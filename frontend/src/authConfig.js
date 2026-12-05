import {LogLevel} from "@azure/msal-browser";

export const msalConfig = {
    auth: {
        clientId: "8989d510-753a-484e-aace-b9094acf917a",
        authority: "https://login.microsoftonline.com/common",
        redirectUri: "https://redesigned-telegram-v6grgpw5vp9x2xxwq-5173.app.github.dev/blank.html",
        postLogoutRedirectUri: "https://redesigned-telegram-v6grgpw5vp9x2xxwq-5173.app.github.dev/",
    },
    cache: {
        cacheLocation: "sessionStorage",
        storeAuthStateInCookie: false,
    },
    system: {
        loggerOptions: {
            loggerCallback: (level, message, containsPii) => {
                if (containsPii) {
                    return;
                }
                if (level === LogLevel.Error) {
                    console.error(message);
                }
            },
        },
    },
};

export const loginRequest = {
    redirectUri: "https://redesigned-telegram-v6grgpw5vp9x2xxwq-5173.app.github.dev/",
    scopes: ["openid", 
        "profile", 
        "email",
        "api://8989d510-753a-484e-aace-b9094acf917a/access_as_user"],
};