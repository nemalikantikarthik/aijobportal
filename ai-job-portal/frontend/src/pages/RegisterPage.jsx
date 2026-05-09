import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { register, clearError } from "../store/slices/authSlice";
import { Bot } from "lucide-react";
import { Button, Input } from "../components/common/UI";
import toast from "react-hot-toast";

export default function RegisterPage() {
  const dispatch  = useDispatch();
  const navigate  = useNavigate();
  const { loading, error, token } = useSelector((s) => s.auth);

  const [form, setForm] = useState({ full_name: "", email: "", password: "", confirm: "" });

  useEffect(() => { if (token) navigate("/dashboard"); }, [token, navigate]);
  useEffect(() => { if (error) { toast.error(error); dispatch(clearError()); } }, [error, dispatch]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.full_name || !form.email || !form.password) return toast.error("Please fill all fields");
    if (form.password !== form.confirm) return toast.error("Passwords do not match");
    if (form.password.length < 8) return toast.error("Password must be at least 8 characters");
    dispatch(register({ full_name: form.full_name, email: form.email, password: form.password }));
  };

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="w-14 h-14 bg-violet-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
            <Bot size={28} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-slate-100">Create your account</h1>
          <p className="text-slate-400 text-sm mt-1">Start automating your job search today</p>
        </div>

        <form onSubmit={handleSubmit} className="bg-slate-900 border border-slate-800 rounded-2xl p-8 space-y-4">
          <Input label="Full Name" placeholder="Jane Smith" value={form.full_name} onChange={set("full_name")} />
          <Input label="Email" type="email" placeholder="you@example.com" value={form.email} onChange={set("email")} />
          <Input label="Password" type="password" placeholder="Min 8 characters" value={form.password} onChange={set("password")} />
          <Input label="Confirm Password" type="password" placeholder="Repeat password" value={form.confirm} onChange={set("confirm")} />

          <Button type="submit" className="w-full mt-2" loading={loading}>
            Create Account
          </Button>

          <p className="text-center text-sm text-slate-400">
            Already have an account?{" "}
            <Link to="/login" className="text-violet-400 hover:text-violet-300 font-medium">
              Sign in
            </Link>
          </p>
        </form>

        <p className="text-center text-xs text-slate-500 mt-4">
          By creating an account, you agree to our Terms of Service and Privacy Policy.
        </p>
      </div>
    </div>
  );
}
