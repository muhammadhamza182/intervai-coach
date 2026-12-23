import { RouterProvider } from 'react-router';
import { router } from './routes';
import { Toaster } from './components/ui/sonner';

export default function App() {
  return (
    <>
      {import.meta.env.VITE_RECRUITER_DEMO === 'true' && (
        <div className="bg-amber-100 text-amber-950 text-center text-sm px-4 py-2 border-b border-amber-300">
          Educational FYP demo · Synthetic data only · Not for hiring decisions · Do not upload personal resumes or record sensitive audio.
        </div>
      )}
      <RouterProvider router={router} />
      <Toaster position="top-right" richColors />
    </>
  );
}
