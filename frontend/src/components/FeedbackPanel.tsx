import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setFeedback } from '../store/optimizationSlice';
import { RootState } from '../store';
import { submitFeedback } from '../api';
import { ThumbsUp, ThumbsDown, MessageSquare, Send } from 'lucide-react';
import toast from 'react-hot-toast';

export const FeedbackPanel: React.FC = () => {
  const dispatch = useDispatch();
  const { result, feedback } = useSelector((state: RootState) => state.optimization);
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!result) return null;

  const handleRating = async (rating: -1 | 0 | 1) => {
    dispatch(setFeedback({ rating }));

    if (result.optimizationId) {
      setSubmitting(true);
      try {
        await submitFeedback(result.optimizationId, rating, comment);
        toast.success('Feedback submitted! Adaptive learning updated.');
      } catch (err) {
        toast.error('Failed to submit feedback');
      } finally {
        setSubmitting(false);
      }
    }
  };

  const handleSubmitComment = async () => {
    if (!comment.trim() || !result.optimizationId) return;

    setSubmitting(true);
    try {
      await submitFeedback(result.optimizationId, feedback.rating || 0, comment);
      toast.success('Comment submitted!');
      setComment('');
    } catch (err) {
      toast.error('Failed to submit comment');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4">
      <h3 className="text-sm font-semibold text-gray-800 mb-3">How was this optimization?</h3>

      <div className="flex items-center gap-3 mb-3">
        <button
          onClick={() => handleRating(1)}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
            feedback.rating === 1
              ? 'bg-success-50 text-success-700 border border-success-200'
              : 'bg-gray-50 text-gray-600 hover:bg-gray-100 border border-gray-200'
          }`}
        >
          <ThumbsUp size={16} />
          Helpful
        </button>
        <button
          onClick={() => handleRating(-1)}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
            feedback.rating === -1
              ? 'bg-danger-50 text-danger-700 border border-danger-200'
              : 'bg-gray-50 text-gray-600 hover:bg-gray-100 border border-gray-200'
          }`}
        >
          <ThumbsDown size={16} />
          Not Helpful
        </button>
      </div>

      <div className="flex items-center gap-2">
        <div className="flex-1 relative">
          <MessageSquare size={14} className="absolute left-3 top-2.5 text-gray-400" />
          <input
            type="text"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Add a comment (optional)..."
            className="w-full pl-9 pr-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <button
          onClick={handleSubmitComment}
          disabled={submitting || !comment.trim()}
          className="p-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 transition-colors"
        >
          <Send size={14} />
        </button>
      </div>
    </div>
  );
};
