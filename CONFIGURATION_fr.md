# [![OAuth2OOo logo][1]][2] Guide de référence de la configuration déclarative (`OAuth2OOo.xcu`)

**This [document][3] in English.**

Concernant l'installation, la configuration et l'utilisation, veuillez consulter la **[documentation][4]**.

Ce document décrit la syntaxe XML utilisée dans `OAuth2OOo.xcu` (définie par le schéma `OAuth2OOo.xcs`) pour configurer de manière purement déclarative les fournisseurs OAuth 2.0 / PKCE, les portées (`Scopes`), les correspondances d'URL (`Urls`) et les utilisateurs enregistrés (`Users`).

---

## 1. Architecture globale de la configuration

La résolution d'un jeton d'accès par `OAuth2OOo` suit une chaîne en trois étapes :

1. **`Urls`** : Associe un préfixe d'URL ou un nom d'hôte d'API (ex. `gmail.googleapis.com`) à un nom de portée (`Scope`).
2. **`Scopes`** : Associe ce nom de portée (ex. `Google Mail`) à un fournisseur (`Provider`) et à une liste de permissions OAuth2 (`Values`).
3. **`Providers`** : Définit les paramètres OAuth 2.0 / PKCE du fournisseur (`Google`, `Microsoft`, `Yahoo`, ou tout fournisseur personnalisé), ses trois points de terminaison (`Authorization`, `Token`, `RefreshToken`) ainsi que le cache des jetons par utilisateur (`Users`).

---

## 2. Paramètres généraux du composant

| Propriété | Type | Défaut | Description |
| :--- | :--- | :--- | :--- |
| `UnoWizard` | `xs:boolean` | `false` | Active l'assistant graphique UNO pour le flux d'autorisation. |
| `ConnectTimeout` | `xs:short` | `5` | Délai d'expiration de connexion HTTP (en secondes). |
| `ReadTimeout` | `xs:short` | `30` | Délai d'expiration de lecture HTTP (en secondes). |
| `HandlerTimeout` | `xs:short` | `180` | Délai maximal d'attente de la réponse du navigateur lors de l'authentification (en secondes). |
| `BaseUrl` | `xs:string` | — | URL de base de la page de redirection/enregistrement. |
| `Language` | `xs:string` *(localisé)* | `_en` / `_fr` | Suffixe de langue transmis aux pages de connexion (`${Language}`). |

---

## 3. Correspondances d'URL et Portées (`Urls` & `Scopes`)

### `Urls` (`UrlSet`)
Chaque nœud sous `Urls` porte comme `oor:name` le nom d'hôte ou le chemin d'API cible :

```xml
<node oor:name="gmail.googleapis.com" oor:op="fuse">
  <prop oor:name="Scope">
    <value>Google Mail</value>
  </prop>
</node>
```

### `Scopes` (`ScopeSet`)
Chaque nœud sous `Scopes` regroupe les permissions OAuth2 associées à un fournisseur :

| Propriété | Type | Description |
| :--- | :--- | :--- |
| `Provider` | `xs:string` | Nom du nœud fournisseur correspondant sous `Providers` (ex. `Google`, `Microsoft`). |
| `Values` | `oor:string-list` | Liste des scopes OAuth2 séparés par des espaces (injectés dans `${Scopes}`). |

```xml
<node oor:name="Google Mail" oor:op="fuse">
  <prop oor:name="Provider"><value>Google</value></prop>
  <prop oor:name="Values">
    <value>https://www.googleapis.com/auth/gmail.modify</value>
  </prop>
</node>
```

---

## 4. Déclaration d'un fournisseur (`Providers` / `ProviderSet`)

Chaque nœud sous `Providers` définit un serveur d'autorisation OAuth 2.0 complet.

### Propriétés du fournisseur

| Propriété | Type | Description |
| :--- | :--- | :--- |
| `ClientId` | `xs:string` | Identifiant client OAuth2 (`${ClientId}`). |
| `ClientSecret` | `xs:string` | Secret client OAuth2 (`${ClientSecret}`, vide pour les clients publics PKCE). |
| `RedirectUri` | `xs:string` | URI de redirection (`${RedirectUri}`, supporte `http://localhost:${Port}` ou une URL HTTPS). |
| `CodeChallengeMethod` | `xs:string` | Méthode PKCE (`S256` ou `plain`, injectée dans `${CodeChallengeMethod}`). |
| `SignIn` | `xs:string` | Modèle/gabarit optionnel de page de connexion personnalisée. |
| `Authorization` | `QuerySet` | Requête GET d'ouverture dans le navigateur pour le consentement utilisateur. |
| `Token` | `RequestSet` | Requête POST d'échange du code d'autorisation contre les jetons (`access_token`, `refresh_token`). |
| `RefreshToken` | `RequestSet` | Requête POST de renouvellement d'un jeton expiré. |
| `Users` | `set` (`UserSet`) | Stockage persistant des jetons par adresse e-mail/identifiant utilisateur. |

### Étape 1 : Autorisation navigateur (`Authorization` / `QuerySet`)
* **`Url`** : URL de l'endpoint d'autorisation OAuth2.
* **`Arguments`** : Objet JSON des paramètres de requête URL.
* **Variables disponibles :** `${ClientId}`, `${RedirectUri}`, `${Scopes}`, `${State}`, `${CodeChallenge}`, `${CodeChallengeMethod}`, `${User}`, `${Language}`.

### Étape 2 & 3 : Échange et renouvellement de jetons (`Token` & `RefreshToken` / `RequestSet`)
Utilise le même moteur déclaratif que `eMailerOOo` :
* **`Name`** : Nom interne de l'action (`getToken`, `getRefreshToken`).
* **`Method`** : Méthode HTTP (`POST`).
* **`Url`** : Endpoint de jeton du fournisseur.
* **`Arguments`** : Objet JSON décrivant les en-têtes (`Headers`) et le corps encodé (`Form` ou `Json`).
  * Variables disponibles : `${ClientId}`, `${ClientSecret}`, `${RedirectUri}`, `${Scopes}`, `${Code}`, `${CodeVerifier}`, `${RefreshToken}`, ainsi que toute variable calculée dans `Parameters`.
* **`Parameters`** (`ParameterSet`) : Transformations chaînées par ordre alphabétique (`Parameter1`, `Parameter2`...).
  * *Exemple Yahoo (`BasicAuth`)* : `${ClientId}:${ClientSecret}` → `encode` → `base64` → `decode` → `Basic ${BasicCode}`.
* **`Responses`** (`ResponseSet`) : Extraction événementielle (`ijson`) des champs JSON retournés :
  * `AccessToken` : `<value>access_token string</value>`
  * `RefreshToken` : `<value>refresh_token string</value>`
  * `ExpiresIn` : `<value>expires_in number</value>`

---

## 5. Cache des utilisateurs (`Users` / `UserSet`)

Lorsqu'un utilisateur s'authentifie, `OAuth2OOo` enregistre automatiquement son état sous `Providers/<Fournisseur>/Users/<Utilisateur>` :

| Propriété | Type | Description |
| :--- | :--- | :--- |
| `RefreshToken` | `xs:string` | Jeton de rafraîchissement longue durée. |
| `AccessToken` | `xs:string` | Dernier jeton d'accès obtenu. |
| `NeverExpires` | `xs:boolean` | Indique si le jeton d'accès n'expire pas. |
| `TimeStamp` | `xs:int` | Horodatage Unix d'expiration du jeton d'accès. |
| `Scopes` | `oor:string-list` | Liste des portées accordées pour cet utilisateur. |


[1]: <img/oauth2.svg#collapse>
[2]: <https://prrvchr.github.io/OAuth2OOo/configuration/fr/>
[3]: <CONFIGURATION.md>
[4]: <README_fr.md>
