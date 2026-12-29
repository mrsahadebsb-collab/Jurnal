# Barman Trading Journal - UI Screen Descriptions

## 1. Authentication Screens

### 1.1 Login Screen
- **Purpose**: User authentication to access the app
- **Fields**:
  - Email input (with validation)
  - Password input (toggle show/hide)
- **Actions**:
  - Login button (primary)
  - Forgot password link
  - Sign up link (navigates to registration)
- **Loading State**: Spinner on login button during auth call
- **Error State**: Error banner with specific message (invalid credentials, network error)
- **Empty States**: N/A

### 1.2 Registration Screen
- **Purpose**: Create new user account
- **Fields**:
  - Full name input
  - Email input (with validation)
  - Password input (min 8 chars, toggle show/hide)
  - Confirm password input
- **Actions**:
  - Register button (primary)
  - Login link (navigates to login)
- **Validation**:
  - Passwords match
  - Email format valid
  - Full name not empty
- **Loading State**: Spinner during registration
- **Success**: Auto-login after registration, navigate to dashboard

### 1.3 Forgot Password Screen
- **Purpose**: Initiate password reset
- **Fields**:
  - Email input (validation)
- **Actions**:
  - Send reset link button
- **Success Message**: "Reset link sent to your email"
- **Loading State**: Spinner on button