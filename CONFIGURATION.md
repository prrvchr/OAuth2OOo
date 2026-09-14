# [![OAuth2OOo logo][1]][2] Declarative Configuration Reference Guide (`OAuth2OOo.xcu`)

**Ce [document][3] en français.**

Regarding installation, configuration and use, please consult the **[documentation][4]**.

This document describes the XML syntax used in `OAuth2OOo.xcu` (defined by the `OAuth2OOo.xcs` schema) to declaratively configure OAuth 2.0 / PKCE providers, scopes (`Scopes`), URL mappings (`Urls`), and cached user tokens (`Users`).

---

## 1. Configuration Resolution Flow

When an application requests an OAuth2 token, `OAuth2OOo` resolves the configuration in three steps:

1. **`Urls`**: Maps a target API hostname or path prefix (e.g., `gmail.googleapis.com`) to a logical scope name (`Scope`).
2. **`Scopes`**: Maps that logical scope name (e.g., `Google Mail`) to a `Provider` and a list of OAuth2 permission strings (`Values`).
3. **`Providers`**: Defines the OAuth 2.0 / PKCE endpoints and credentials for the provider (`Google`, `Microsoft`, `Yahoo`, or any custom provider), along with per-user cached tokens (`Users`).

---

## 2. Global Component Properties

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `UnoWizard` | `xs:boolean` | `false` | Enables the UNO graphical wizard for the authorization flow. |
| `ConnectTimeout` | `xs:short` | `5` | HTTP connection timeout (in seconds). |
| `ReadTimeout` | `xs:short` | `30` | HTTP read timeout (in seconds). |
| `HandlerTimeout` | `xs:short` | `180` | Maximum time to wait for browser callback completion (in seconds). |
| `BaseUrl` | `xs:string` | — | Base URL for registration/redirect pages. |
| `Language` | `xs:string` *(localized)* | `_en` / `_fr` | Language suffix forwarded to sign-in pages (`${Language}`). |

---

## 3. URL Mappings and Scopes (`Urls` & `Scopes`)

### `Urls` (`UrlSet`)
Each node under `Urls` uses the target API host/path as its `oor:name`:

```xml
<node oor:name="gmail.googleapis.com" oor:op="fuse">
  <prop oor:name="Scope">
    <value>Google Mail</value>
  </prop>
</node>
```

### `Scopes` (`ScopeSet`)
Each node under `Scopes` groups OAuth2 permissions for a given provider:

| Property | Type | Description |
| :--- | :--- | :--- |
| `Provider` | `xs:string` | Name of the matching provider node under `Providers` (e.g., `Google`, `Microsoft`). |
| `Values` | `oor:string-list` | Space-separated OAuth2 scopes injected into `${Scopes}`. |

```xml
<node oor:name="Google Mail" oor:op="fuse">
  <prop oor:name="Provider"><value>Google</value></prop>
  <prop oor:name="Values">
    <value>https://www.googleapis.com/auth/gmail.modify</value>
  </prop>
</node>
```

---

## 4. Provider Definition (`Providers` / `ProviderSet`)

Each node under `Providers` defines a complete OAuth 2.0 / PKCE authorization server.

### Provider Properties

| Property | Type | Description |
| :--- | :--- | :--- |
| `ClientId` | `xs:string` | OAuth2 client identifier (`${ClientId}`). |
| `ClientSecret` | `xs:string` | OAuth2 client secret (`${ClientSecret}`, empty for public PKCE clients). |
| `RedirectUri` | `xs:string` | Redirect URI (`${RedirectUri}`, supports `http://localhost:${Port}` or an HTTPS URL). |
| `CodeChallengeMethod` | `xs:string` | PKCE challenge method (`S256` or `plain`, injected into `${CodeChallengeMethod}`). |
| `SignIn` | `xs:string` | Optional custom sign-in page template identifier. |
| `Authorization` | `QuerySet` | Browser GET request used to initiate user consent. |
| `Token` | `RequestSet` | POST request exchanging the authorization code for tokens (`access_token`, `refresh_token`). |
| `RefreshToken` | `RequestSet` | POST request renewing an expired access token. |
| `Users` | `set` (`UserSet`) | Persistent token storage keyed by user email/identifier. |

### Step 1: Browser Authorization (`Authorization` / `QuerySet`)
* **`Url`**: OAuth2 authorization endpoint URL.
* **`Arguments`**: JSON object of query parameters.
* **Available variables:** `${ClientId}`, `${RedirectUri}`, `${Scopes}`, `${State}`, `${CodeChallenge}`, `${CodeChallengeMethod}`, `${User}`, `${Language}`.

### Steps 2 & 3: Token Exchange and Renewal (`Token` & `RefreshToken` / `RequestSet`)
Uses the same declarative engine as `eMailerOOo`:
* **`Name`**: Internal action name (`getToken`, `getRefreshToken`).
* **`Method`**: HTTP method (`POST`).
* **`Url`**: Provider token endpoint URL.
* **`Arguments`**: JSON object defining HTTP headers (`Headers`) and encoded payload (`Form` or `Json`).
  * Available variables: `${ClientId}`, `${ClientSecret}`, `${RedirectUri}`, `${Scopes}`, `${Code}`, `${CodeVerifier}`, `${RefreshToken}`, plus any computed variable from `Parameters`.
* **`Parameters`** (`ParameterSet`): Chained transformations executed in alphabetical order (`Parameter1`, `Parameter2`...).
  * *Yahoo `BasicAuth` example*: `${ClientId}:${ClientSecret}` → `encode` → `base64` → `decode` → `Basic ${BasicCode}`.
* **`Responses`** (`ResponseSet`): Streaming JSON extraction rules (`ijson`):
  * `AccessToken`: `<value>access_token string</value>`
  * `RefreshToken`: `<value>refresh_token string</value>`
  * `ExpiresIn`: `<value>expires_in number</value>`

---

## 5. User Token Cache (`Users` / `UserSet`)

Once a user completes authentication, `OAuth2OOo` automatically stores their credentials under `Providers/<Provider>/Users/<User>`:

| Property | Type | Description |
| :--- | :--- | :--- |
| `RefreshToken` | `xs:string` | Long-lived refresh token. |
| `AccessToken` | `xs:string` | Most recently issued access token. |
| `NeverExpires` | `xs:boolean` | Whether the access token never expires. |
| `TimeStamp` | `xs:int` | Unix expiration timestamp for the access token. |
| `Scopes` | `oor:string-list` | List of granted scopes for this user. |


[1]: <img/oauth2.svg#collapse>
[2]: <https://prrvchr.github.io/OAuth2OOo/configuration/>
[3]: <CONFIGURATION_fr.md>
[4]: <README.md>
