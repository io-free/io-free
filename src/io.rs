//! # Io token
//!
//! The zero-sized token coroutines ask their requests through. Each domain
//! crate adds its methods as a trait on [`Io`] (io-net's `NetAsk`, say);
//! this module holds the generic part: any request, a peek at a stream's
//! unread bytes, and an event emitted to the host.

use core::marker::PhantomData;

use crate::{
    buffer::{Handle, ReadView},
    driver::{Emitting, Peek, Yielding},
    vocab::{Emits, Request, Vocab, Yields},
};

/// The closure of a request whose reply is handed over as is.
pub type AsIs<T> = fn(T) -> T;

/// A zero-sized token carrying the vocabulary, so callers infer it.
pub struct Io<V>(PhantomData<fn() -> V>);

impl<V: Vocab> Io<V> {
    /// Creates the token.
    pub const fn new() -> Self {
        Self(PhantomData)
    }

    /// Asks `r#yield`; `then` sees the reply and returns what outlives it.
    ///
    /// The reply may borrow the host's buffers, hence the closure.
    pub fn r#yield<Q, F, T>(self, ask: Q::Params, then: F) -> Yielding<V, Q, F>
    where
        V: Yields<Q>,
        Q: Request,
        F: for<'r> FnOnce(Q::Output<'r>) -> T,
    {
        Yielding::new(ask, then)
    }

    /// Lends the unread bytes of a stream without reading any, as a read.
    ///
    /// No host sees it: the pump answers from its own buffer.
    pub fn peek<F, T>(self, handle: Handle, then: F) -> Peek<V, F>
    where
        F: for<'r> FnOnce(ReadView<'r>) -> T,
    {
        Peek::new(handle, then)
    }

    /// Emits `event`, queued for the host and handed over at the next yield
    /// or at completion, in order; the coroutine is never suspended.
    pub fn emit<E>(self, event: E) -> Emitting<V, E>
    where
        V: Emits<E>,
    {
        Emitting::new(event)
    }
}

impl<V> Clone for Io<V> {
    fn clone(&self) -> Self {
        *self
    }
}

impl<V> Copy for Io<V> {}

impl<V: Vocab> Default for Io<V> {
    fn default() -> Self {
        Self::new()
    }
}
