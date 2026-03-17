import { BrowserRouter, Routes, Route } from "react-router-dom"
import Landing from "./pages/Landing"
import Login from "./pages/Login"
import Dashboard from "./pages/Dashboard"
import LeadQualificationForm from "./pages/LeadQualificationForm"
import ErrorBoundary from "./ErrorBoundary"

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />

        <Route path="/qualify" element={<LeadQualificationForm />} />
        <Route path="/form" element={<LeadQualificationForm />} />

        <Route
          path="/dashboard"
          element={
            <ErrorBoundary>
              <Dashboard />
            </ErrorBoundary>
          }
        />
      </Routes>
    </BrowserRouter>
  )
}

export default App
