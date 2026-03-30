import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'
import LoginPage from './components/auth/LoginPage'
import OAuthCallback from './components/auth/OAuthCallback'
import PendingApproval from './components/auth/PendingApproval'
import AppShell from './components/layout/AppShell'
import ProblemList from './components/problems/ProblemList'
import ChannelView from './components/channel/ChannelView'
import ProposalList from './components/proposals/ProposalList'
import ProposalDetail from './components/proposals/ProposalDetail'
import SubmitProposal from './components/proposals/SubmitProposal'
import UserManagement from './components/admin/UserManagement'
import ProtectedRoute from './components/shared/ProtectedRoute'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/oauth/callback" element={<OAuthCallback />} />
      <Route path="/pending" element={<PendingApproval />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppShell />}>
          <Route path="/" element={<Navigate to="/problems" replace />} />
          <Route path="/problems" element={<ProblemList />} />
          <Route path="/problems/:problemId" element={<ChannelView />} />
          <Route path="/proposals" element={<ProposalList />} />
          <Route path="/proposals/new" element={<SubmitProposal />} />
          <Route path="/proposals/:proposalId" element={<ProposalDetail />} />
          <Route path="/admin/users" element={<UserManagement />} />
        </Route>
      </Route>
    </Routes>
  )
}
